import React, { useState } from 'react';
import { Card, Form, Input, Button, message, Space, Descriptions, Tag, Alert } from 'antd';
import { SafetyOutlined, LoadingOutlined } from '@ant-design/icons';
import { useMutation } from '@tanstack/react-query';
import { ticketApi } from '@/services/api';
import type { Ticket, RiskLevel } from '@/types';

const { TextArea } = Input;

const getRiskLevelColor = (level: RiskLevel): string => {
  const colors: Record<RiskLevel, string> = {
    high: 'red',
    medium: 'orange',
    low: 'green',
    none: 'default'
  };
  return colors[level] || 'default';
};

const getRiskLevelText = (level: RiskLevel): string => {
  const texts: Record<RiskLevel, string> = {
    high: '🔴 高风险',
    medium: '🟡 中风险',
    low: '🟢 低风险',
    none: '⚪ 无风险'
  };
  return texts[level] || level;
};

const CreateTicket: React.FC = () => {
  const [form] = Form.useForm();
  const [analysisResult, setAnalysisResult] = useState<Ticket | null>(null);

  const createMutation = useMutation({
    mutationFn: ticketApi.create,
    onSuccess: (data) => {
      message.success('工单创建成功，分析完成！');
      setAnalysisResult(data);
      form.resetFields();
    },
    onError: (error: any) => {
      message.error(error.response?.data?.detail || '创建失败');
    }
  });

  const onFinish = (values: any) => {
    createMutation.mutate(values);
  };

  return (
    <div style={{ maxWidth: 1200, margin: '0 auto', padding: '24px' }}>
      <Space direction="vertical" size="large" style={{ width: '100%' }}>
        <Card 
          title={
            <Space>
              <SafetyOutlined />
              <span>提交客户投诉内容</span>
            </Space>
          }
        >
          <Form
            form={form}
            layout="vertical"
            onFinish={onFinish}
            autoComplete="off"
          >
            <Form.Item
              label="投诉内容"
              name="content"
              rules={[
                { required: true, message: '请输入投诉内容' },
                { min: 10, message: '内容至少10个字符' }
              ]}
            >
              <TextArea
                rows={8}
                placeholder="请输入客户投诉的详细内容..."
                showCount
                maxLength={2000}
              />
            </Form.Item>

            <Form.Item
              label="客户姓名"
              name="customer_name"
            >
              <Input placeholder="选填" />
            </Form.Item>

            <Form.Item
              label="联系方式"
              name="customer_contact"
            >
              <Input placeholder="手机号或邮箱（选填）" />
            </Form.Item>

            <Form.Item>
              <Button
                type="primary"
                htmlType="submit"
                size="large"
                loading={createMutation.isPending}
                icon={createMutation.isPending ? <LoadingOutlined /> : <SafetyOutlined />}
                block
              >
                {createMutation.isPending ? '正在分析...' : '提交并分析'}
              </Button>
            </Form.Item>
          </Form>
        </Card>

        {analysisResult && (
          <Card title="分析结果" type="inner">
            <Space direction="vertical" size="middle" style={{ width: '100%' }}>
              {/* 风险等级提示 */}
              {analysisResult.risk_level === 'high' && (
                <Alert
                  message="高风险预警"
                  description="该工单已被标记为高风险，已自动置顶并触发预警通知。"
                  type="error"
                  showIcon
                />
              )}

              <Descriptions bordered column={2}>
                <Descriptions.Item label="工单编号" span={2}>
                  <Tag color="blue">{analysisResult.ticket_id}</Tag>
                </Descriptions.Item>
                
                <Descriptions.Item label="风险等级">
                  <Tag color={getRiskLevelColor(analysisResult.risk_level)}>
                    {getRiskLevelText(analysisResult.risk_level)}
                  </Tag>
                </Descriptions.Item>
                
                <Descriptions.Item label="风险分数">
                  <span style={{ 
                    fontSize: '18px', 
                    fontWeight: 'bold',
                    color: analysisResult.risk_score >= 80 ? '#ff4d4f' : 
                           analysisResult.risk_score >= 50 ? '#faad14' : '#52c41a'
                  }}>
                    {analysisResult.risk_score}
                  </span> / 100
                </Descriptions.Item>

                <Descriptions.Item label="情感分值">
                  {analysisResult.sentiment_score >= 0 ? (
                    <Tag color="success">
                      {analysisResult.sentiment_score > 0 ? '正面' : '中性'}
                    </Tag>
                  ) : (
                    <Tag color="error">负面 ({analysisResult.sentiment_score})</Tag>
                  )}
                </Descriptions.Item>

                <Descriptions.Item label="优先级">
                  {analysisResult.priority}
                </Descriptions.Item>

                {analysisResult.matched_keywords && analysisResult.matched_keywords.length > 0 && (
                  <Descriptions.Item label="检测到的敏感词" span={2}>
                    <Space wrap>
                      {analysisResult.matched_keywords.map((kw, index) => (
                        <Tag 
                          key={index} 
                          color={kw.severity >= 8 ? 'red' : kw.severity >= 6 ? 'orange' : 'blue'}
                        >
                          {kw.word} ({kw.category})
                        </Tag>
                      ))}
                    </Space>
                  </Descriptions.Item>
                )}

                {analysisResult.ai_summary && (
                  <Descriptions.Item label="AI摘要" span={2}>
                    {analysisResult.ai_summary}
                  </Descriptions.Item>
                )}

                {analysisResult.ai_analysis && (
                  <Descriptions.Item label="风险分析" span={2}>
                    {analysisResult.ai_analysis}
                  </Descriptions.Item>
                )}

                <Descriptions.Item label="创建时间" span={2}>
                  {new Date(analysisResult.created_at).toLocaleString('zh-CN')}
                </Descriptions.Item>
              </Descriptions>
            </Space>
          </Card>
        )}
      </Space>
    </div>
  );
};

export default CreateTicket;
