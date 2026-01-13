"""
AI分析服务
集成OpenAI GPT-4和本地模型进行语义分析
"""
import time
import json
from typing import Dict, List, Optional
import httpx
from loguru import logger

from app.core.config import settings


class AIAnalyzer:
    """AI分析器"""
    
    def __init__(self):
        self.use_openai = settings.USE_OPENAI
        self.openai_api_key = settings.OPENAI_API_KEY
        self.openai_model = settings.OPENAI_MODEL
        self.openai_base_url = settings.OPENAI_BASE_URL
        
        if self.use_openai and not self.openai_api_key:
            logger.warning("OpenAI API Key未配置，将使用模拟分析")
            self.use_openai = False
    
    async def analyze_content(self, content: str, matched_keywords: List[Dict]) -> Dict:
        """
        分析内容的语义、情感和风险
        
        Args:
            content: 待分析的文本
            matched_keywords: 匹配到的敏感词
        
        Returns:
            {
                "sentiment_score": float,  # 情感分数 -1到1
                "risk_analysis": str,      # 风险分析
                "summary": str,            # 内容摘要
                "entities": dict,          # 实体识别
                "recommendations": list     # 处理建议
            }
        """
        start_time = time.time()
        
        try:
            if self.use_openai:
                result = await self._analyze_with_openai(content, matched_keywords)
            else:
                result = self._analyze_with_rules(content, matched_keywords)
            
            result["processing_time"] = round(time.time() - start_time, 3)
            return result
            
        except Exception as e:
            logger.error(f"AI分析失败: {e}")
            # 降级到规则分析
            result = self._analyze_with_rules(content, matched_keywords)
            result["processing_time"] = round(time.time() - start_time, 3)
            result["error"] = str(e)
            return result
    
    async def _analyze_with_openai(self, content: str, matched_keywords: List[Dict]) -> Dict:
        """使用OpenAI进行分析"""
        
        # 构建提示词
        keywords_info = "\n".join([
            f"- {kw['word']} (类别: {kw['category']}, 严重度: {kw['severity']})"
            for kw in matched_keywords
        ]) if matched_keywords else "无"
        
        prompt = f"""你是一个专业的客服投诉内容分析专家。请分析以下客户投诉内容的风险等级和情感倾向。

投诉内容：
{content}

已检测到的敏感词：
{keywords_info}

请按以下JSON格式返回分析结果：
{{
    "sentiment_score": <-1到1之间的数值，-1表示非常负面，0表示中性，1表示正面>,
    "risk_analysis": "<详细的风险分析，包括可能的影响和严重性>",
    "summary": "<用一句话总结投诉的核心问题>",
    "entities": {{
        "persons": [<涉及的人名>],
        "organizations": [<涉及的组织/公司名>],
        "products": [<涉及的产品/服务>],
        "locations": [<涉及的地点>]
    }},
    "recommendations": [<处理建议列表，至少3条>],
    "urgency_level": "<紧急程度: high/medium/low>",
    "public_opinion_risk": <0-100的舆情风险评分>
}}

请只返回JSON，不要包含任何其他文字。"""
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.openai_base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.openai_api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.openai_model,
                        "messages": [
                            {"role": "system", "content": "你是一个专业的客服投诉内容分析专家，擅长识别风险和评估情感。"},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.3,
                        "max_tokens": 1000
                    }
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content_text = result["choices"][0]["message"]["content"].strip()
                    
                    # 提取JSON
                    if "```json" in content_text:
                        content_text = content_text.split("```json")[1].split("```")[0].strip()
                    elif "```" in content_text:
                        content_text = content_text.split("```")[1].split("```")[0].strip()
                    
                    analysis = json.loads(content_text)
                    return analysis
                else:
                    logger.error(f"OpenAI API错误: {response.status_code} - {response.text}")
                    raise Exception(f"API调用失败: {response.status_code}")
                    
        except Exception as e:
            logger.error(f"OpenAI分析失败: {e}")
            raise
    
    def _analyze_with_rules(self, content: str, matched_keywords: List[Dict]) -> Dict:
        """使用规则进行基础分析（降级方案）"""
        
        # 情感分析
        sentiment_score = self._calculate_sentiment(content, matched_keywords)
        
        # 风险分析
        risk_analysis = self._generate_risk_analysis(content, matched_keywords)
        
        # 生成摘要
        summary = self._generate_summary(content, matched_keywords)
        
        # 实体识别（简单规则）
        entities = self._extract_entities(content)
        
        # 处理建议
        recommendations = self._generate_recommendations(matched_keywords)
        
        # 紧急程度
        urgency_level = self._calculate_urgency(matched_keywords)
        
        # 舆情风险
        public_opinion_risk = self._calculate_opinion_risk(matched_keywords, content)
        
        return {
            "sentiment_score": sentiment_score,
            "risk_analysis": risk_analysis,
            "summary": summary,
            "entities": entities,
            "recommendations": recommendations,
            "urgency_level": urgency_level,
            "public_opinion_risk": public_opinion_risk
        }
    
    def _calculate_sentiment(self, content: str, matched_keywords: List[Dict]) -> float:
        """计算情感分数"""
        negative_words = ["差", "烂", "垃圾", "骗", "气", "怒", "失望", "不满", "投诉", "退款"]
        positive_words = ["好", "满意", "感谢", "优秀", "赞", "棒"]
        
        negative_count = sum(1 for word in negative_words if word in content)
        positive_count = sum(1 for word in positive_words if word in content)
        
        # 敏感词加权
        keyword_weight = -0.1 * len(matched_keywords)
        
        # 计算分数
        base_score = (positive_count - negative_count * 2) / max(len(content) / 10, 1)
        sentiment = max(-1, min(1, base_score + keyword_weight))
        
        return round(sentiment, 2)
    
    def _generate_risk_analysis(self, content: str, matched_keywords: List[Dict]) -> str:
        """生成风险分析"""
        if not matched_keywords:
            return "未检测到明显风险关键词，但建议关注客户情绪和诉求。"
        
        high_risk_kw = [kw for kw in matched_keywords if kw["severity"] >= 8]
        categories = list(set(kw["category"] for kw in matched_keywords))
        
        analysis_parts = []
        
        if high_risk_kw:
            analysis_parts.append(f"检测到{len(high_risk_kw)}个高风险关键词：{', '.join([kw['word'] for kw in high_risk_kw[:3]])}。")
        
        if "法律风险" in categories:
            analysis_parts.append("存在法律诉讼风险，客户可能采取法律手段维权。")
        
        if "舆情风险" in categories:
            analysis_parts.append("存在舆情传播风险，可能通过媒体或社交平台曝光。")
        
        if "监管风险" in categories:
            analysis_parts.append("可能涉及监管部门介入，需要确保合规性。")
        
        analysis_parts.append(f"涉及{len(categories)}个风险类别：{', '.join(categories)}。建议优先处理，避免事态升级。")
        
        return " ".join(analysis_parts)
    
    def _generate_summary(self, content: str, matched_keywords: List[Dict]) -> str:
        """生成摘要"""
        if len(content) <= 50:
            return content
        
        # 简单摘要生成
        if matched_keywords:
            top_keyword = matched_keywords[0]["word"]
            return f"客户投诉涉及{top_keyword}等问题，表达强烈不满，要求处理。"
        
        return content[:50] + "..."
    
    def _extract_entities(self, content: str) -> Dict[str, List[str]]:
        """提取实体（简单规则）"""
        # 这里可以集成更复杂的NER模型
        return {
            "persons": [],
            "organizations": [],
            "products": [],
            "locations": []
        }
    
    def _generate_recommendations(self, matched_keywords: List[Dict]) -> List[str]:
        """生成处理建议"""
        recommendations = [
            "立即联系客户，了解详细情况和诉求",
            "评估问题的真实性和严重程度",
            "制定详细的解决方案和时间表"
        ]
        
        categories = set(kw["category"] for kw in matched_keywords)
        
        if "法律风险" in categories:
            recommendations.append("咨询法务部门，准备相关证据材料")
        
        if "舆情风险" in categories:
            recommendations.append("通知公关部门，准备舆情应对方案")
        
        if "监管风险" in categories:
            recommendations.append("准备监管部门可能的问询材料")
        
        recommendations.append("全程记录处理过程，保留沟通证据")
        
        return recommendations
    
    def _calculate_urgency(self, matched_keywords: List[Dict]) -> str:
        """计算紧急程度"""
        if not matched_keywords:
            return "low"
        
        max_severity = max(kw["severity"] for kw in matched_keywords)
        
        if max_severity >= 8:
            return "high"
        elif max_severity >= 6:
            return "medium"
        else:
            return "low"
    
    def _calculate_opinion_risk(self, matched_keywords: List[Dict], content: str) -> int:
        """计算舆情风险分数"""
        base_risk = 30
        
        # 敏感词加成
        keyword_risk = sum(kw["severity"] for kw in matched_keywords) * 2
        
        # 特定词汇加成
        high_risk_words = ["曝光", "媒体", "记者", "微博", "抖音", "新闻"]
        for word in high_risk_words:
            if word in content:
                keyword_risk += 15
        
        total_risk = min(base_risk + keyword_risk, 100)
        return int(total_risk)


# 创建全局单例
_analyzer_instance = None

def get_ai_analyzer() -> AIAnalyzer:
    """获取AI分析器实例"""
    global _analyzer_instance
    if _analyzer_instance is None:
        _analyzer_instance = AIAnalyzer()
    return _analyzer_instance
