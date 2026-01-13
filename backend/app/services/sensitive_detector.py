"""
敏感词检测服务
使用Aho-Corasick算法实现高效的多模式匹配
"""
import json
from typing import List, Dict, Set, Tuple
from pathlib import Path
import re

from app.core.config import settings
from loguru import logger


class TrieNode:
    """Trie树节点"""
    def __init__(self):
        self.children = {}
        self.is_end = False
        self.word_info = None  # 存储词的完整信息


class SensitiveDetector:
    """敏感词检测器"""
    
    def __init__(self):
        self.root = TrieNode()
        self.sensitive_words = {}
        self._load_sensitive_words()
    
    def _load_sensitive_words(self):
        """加载敏感词库"""
        try:
            # 加载默认敏感词库
            default_path = Path(settings.SENSITIVE_WORDS_PATH)
            if default_path.exists():
                with open(default_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sensitive_words.update(data)
                    logger.info(f"加载默认敏感词库: {len(data)} 个词")
            
            # 加载自定义敏感词库
            custom_path = Path(settings.CUSTOM_WORDS_PATH)
            if custom_path.exists():
                with open(custom_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.sensitive_words.update(data)
                    logger.info(f"加载自定义敏感词库: {len(data)} 个词")
            
            # 构建Trie树
            self._build_trie()
            
        except Exception as e:
            logger.error(f"加载敏感词库失败: {e}")
            # 使用默认敏感词
            self._load_default_words()
    
    def _load_default_words(self):
        """加载默认敏感词"""
        default_words = {
            "投诉": {"category": "服务问题", "severity": 5},
            "退款": {"category": "服务问题", "severity": 6},
            "欺诈": {"category": "严重问题", "severity": 9},
            "诈骗": {"category": "严重问题", "severity": 9},
            "起诉": {"category": "法律风险", "severity": 8},
            "律师": {"category": "法律风险", "severity": 7},
            "曝光": {"category": "舆情风险", "severity": 8},
            "媒体": {"category": "舆情风险", "severity": 7},
            "记者": {"category": "舆情风险", "severity": 7},
            "消协": {"category": "监管风险", "severity": 8},
            "工商局": {"category": "监管风险", "severity": 8},
            "12315": {"category": "监管风险", "severity": 8},
            "黑心": {"category": "恶意评价", "severity": 7},
            "骗子": {"category": "恶意评价", "severity": 8},
            "垃圾": {"category": "恶意评价", "severity": 6},
            "差评": {"category": "负面评价", "severity": 5},
            "失望": {"category": "负面情绪", "severity": 4},
            "气愤": {"category": "负面情绪", "severity": 5},
            "维权": {"category": "法律风险", "severity": 7},
            "赔偿": {"category": "服务问题", "severity": 6},
        }
        self.sensitive_words = default_words
        self._build_trie()
        logger.info(f"使用默认敏感词库: {len(default_words)} 个词")
    
    def _build_trie(self):
        """构建Trie树"""
        self.root = TrieNode()
        for word, info in self.sensitive_words.items():
            self._insert_word(word, info)
    
    def _insert_word(self, word: str, info: Dict):
        """插入词到Trie树"""
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.is_end = True
        node.word_info = {
            "word": word,
            "category": info.get("category", "其他"),
            "severity": info.get("severity", 5)
        }
    
    def detect(self, text: str) -> List[Dict]:
        """
        检测文本中的敏感词
        返回: [{"word": "敏感词", "category": "分类", "severity": 严重程度, "positions": [位置]}]
        """
        if not text:
            return []
        
        matches = {}
        text_length = len(text)
        
        # 遍历文本的每个位置
        for i in range(text_length):
            node = self.root
            j = i
            
            # 尝试匹配最长的敏感词
            while j < text_length and text[j] in node.children:
                node = node.children[text[j]]
                
                if node.is_end:
                    word_info = node.word_info
                    word = word_info["word"]
                    
                    if word not in matches:
                        matches[word] = {
                            "word": word,
                            "category": word_info["category"],
                            "severity": word_info["severity"],
                            "positions": []
                        }
                    matches[word]["positions"].append(i)
                
                j += 1
        
        result = list(matches.values())
        
        # 按严重程度排序
        result.sort(key=lambda x: x["severity"], reverse=True)
        
        return result
    
    def calculate_risk_score(self, matches: List[Dict]) -> float:
        """
        根据匹配的敏感词计算风险分数
        返回: 0-100的风险分数
        """
        if not matches:
            return 0.0
        
        # 基础分数：根据最高严重程度
        max_severity = max(m["severity"] for m in matches)
        base_score = max_severity * 10  # 1-10 映射到 10-100
        
        # 数量加成：匹配的敏感词越多，风险越高
        count_bonus = min(len(matches) * 5, 30)  # 最多加30分
        
        # 高严重度词加成
        high_severity_count = sum(1 for m in matches if m["severity"] >= 8)
        severity_bonus = high_severity_count * 10
        
        # 计算最终分数
        total_score = min(base_score + count_bonus + severity_bonus, 100)
        
        return round(total_score, 2)
    
    def add_word(self, word: str, category: str, severity: int):
        """添加新的敏感词"""
        self.sensitive_words[word] = {
            "category": category,
            "severity": severity
        }
        self._insert_word(word, self.sensitive_words[word])
    
    def remove_word(self, word: str):
        """移除敏感词"""
        if word in self.sensitive_words:
            del self.sensitive_words[word]
            # 重建Trie树
            self._build_trie()
    
    def get_categories(self) -> List[str]:
        """获取所有类别"""
        categories = set()
        for info in self.sensitive_words.values():
            categories.add(info.get("category", "其他"))
        return sorted(list(categories))


# 创建全局单例
_detector_instance = None

def get_sensitive_detector() -> SensitiveDetector:
    """获取敏感词检测器实例"""
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = SensitiveDetector()
    return _detector_instance
