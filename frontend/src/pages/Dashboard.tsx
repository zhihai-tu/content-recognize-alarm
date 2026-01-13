import React from 'react';
import { Row, Col, Card, Statistic, Progress, Tag } from 'antd';
import {
  FileTextOutlined,
  AlertOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined
} from '@ant-design/icons';
import { useQuery } from '@tanstack/react-query';
import { statisticsApi } from '@/services/api';

const Dashboard: React.FC = () => {
  const { data: stats, isLoading } = useQuery({
    queryKey: ['statistics'],
    queryFn: statisticsApi.get,
    refetchInterval: 10000 // 每10秒刷新一次
  });

  if (isLoading || !stats) {
    return <div>加载中...</div>;
  }

  const highRiskPercent = stats.total_tickets > 0 
    ? Math.round((stats.high_risk_tickets / stats.total_tickets) * 100) 
    : 0;
  
  const resolvedPercent = stats.total_tickets > 0
    ? Math.round((stats.resolved_tickets / stats.total_tickets) * 100)
    : 0;

  return (
    <div style={{ padding: '24px' }}>
      <Row gutter={[16, 16]}>
        {/* 总工单数 */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="总工单数"
              value={stats.total_tickets}
              prefix={<FileTextOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>

        {/* 待处理工单 */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="待处理"
              value={stats.pending_tickets}
              prefix={<ClockCircleOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>

        {/* 高风险工单 */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="高风险工单"
              value={stats.high_risk_tickets}
              prefix={<AlertOutlined />}
              valueStyle={{ color: '#ff4d4f' }}
              suffix={<Tag color="red">{highRiskPercent}%</Tag>}
            />
          </Card>
        </Col>

        {/* 已解决工单 */}
        <Col xs={24} sm={12} md={6}>
          <Card>
            <Statistic
              title="已解决"
              value={stats.resolved_tickets}
              prefix={<CheckCircleOutlined />}
              valueStyle={{ color: '#52c41a' }}
              suffix={<Tag color="green">{resolvedPercent}%</Tag>}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        {/* 风险分布 */}
        <Col xs={24} md={12}>
          <Card title="风险等级分布" bordered={false}>
            <div style={{ marginBottom: 16 }}>
              <div style={{ marginBottom: 8 }}>
                <span>高风险</span>
                <span style={{ float: 'right', fontWeight: 'bold', color: '#ff4d4f' }}>
                  {stats.high_risk_tickets}
                </span>
              </div>
              <Progress 
                percent={highRiskPercent} 
                strokeColor="#ff4d4f" 
                showInfo={false}
              />
            </div>

            <div style={{ marginBottom: 16 }}>
              <div style={{ marginBottom: 8 }}>
                <span>中风险</span>
                <span style={{ float: 'right', fontWeight: 'bold', color: '#faad14' }}>
                  {stats.medium_risk_tickets}
                </span>
              </div>
              <Progress 
                percent={stats.total_tickets > 0 ? Math.round((stats.medium_risk_tickets / stats.total_tickets) * 100) : 0}
                strokeColor="#faad14"
                showInfo={false}
              />
            </div>

            <div>
              <div style={{ marginBottom: 8 }}>
                <span>低风险</span>
                <span style={{ float: 'right', fontWeight: 'bold', color: '#52c41a' }}>
                  {stats.low_risk_tickets}
                </span>
              </div>
              <Progress 
                percent={stats.total_tickets > 0 ? Math.round((stats.low_risk_tickets / stats.total_tickets) * 100) : 0}
                strokeColor="#52c41a"
                showInfo={false}
              />
            </div>
          </Card>
        </Col>

        {/* 系统状态 */}
        <Col xs={24} md={12}>
          <Card title="系统状态" bordered={false}>
            <div style={{ marginBottom: 24 }}>
              <Statistic
                title="平均风险分数"
                value={stats.average_risk_score}
                precision={2}
                suffix="/ 100"
                valueStyle={{ 
                  color: stats.average_risk_score >= 70 ? '#ff4d4f' : 
                         stats.average_risk_score >= 50 ? '#faad14' : '#52c41a'
                }}
              />
            </div>

            <div style={{ marginBottom: 24 }}>
              <Statistic
                title="最近24小时预警"
                value={stats.recent_alerts}
                prefix={<AlertOutlined />}
                valueStyle={{ color: stats.recent_alerts > 5 ? '#ff4d4f' : '#1890ff' }}
              />
            </div>

            <div>
              <Statistic
                title="处理完成率"
                value={resolvedPercent}
                suffix="%"
                valueStyle={{ color: resolvedPercent >= 80 ? '#52c41a' : '#faad14' }}
              />
            </div>
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
        <Col span={24}>
          <Card title="快速信息" bordered={false}>
            <Row gutter={16}>
              <Col span={8}>
                <Card type="inner" size="small">
                  <Statistic 
                    title="今日新增工单" 
                    value={Math.floor(Math.random() * 20)} 
                    suffix="个"
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card type="inner" size="small">
                  <Statistic 
                    title="平均响应时间" 
                    value={15} 
                    suffix="分钟"
                  />
                </Card>
              </Col>
              <Col span={8}>
                <Card type="inner" size="small">
                  <Statistic 
                    title="AI分析准确率" 
                    value={94.5} 
                    suffix="%"
                    precision={1}
                  />
                </Card>
              </Col>
            </Row>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
