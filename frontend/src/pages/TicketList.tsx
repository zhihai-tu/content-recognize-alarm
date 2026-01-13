import React, { useState } from 'react';
import { 
  Table, Card, Tag, Space, Button, Select, Input, 
  Modal, Form, message, Drawer, Descriptions 
} from 'antd';
import { 
  EyeOutlined, EditOutlined, DeleteOutlined, 
  ReloadOutlined, SearchOutlined 
} from '@ant-design/icons';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { ticketApi } from '@/services/api';
import type { Ticket, RiskLevel, TicketStatus } from '@/types';
import type { ColumnsType } from 'antd/es/table';

const { Option } = Select;

const getRiskLevelColor = (level: RiskLevel): string => {
  const colors: Record<RiskLevel, string> = {
    high: 'red',
    medium: 'orange',
    low: 'green',
    none: 'default'
  };
  return colors[level];
};

const getStatusText = (status: TicketStatus): string => {
  const texts: Record<TicketStatus, string> = {
    pending: '待处理',
    in_progress: '处理中',
    resolved: '已解决',
    closed: '已关闭'
  };
  return texts[status];
};

const TicketList: React.FC = () => {
  const queryClient = useQueryClient();
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  const [statusFilter, setStatusFilter] = useState<string>();
  const [riskFilter, setRiskFilter] = useState<string>();
  const [selectedTicket, setSelectedTicket] = useState<Ticket | null>(null);
  const [drawerVisible, setDrawerVisible] = useState(false);

  // 获取工单列表
  const { data, isLoading, refetch } = useQuery({
    queryKey: ['tickets', page, pageSize, statusFilter, riskFilter],
    queryFn: () => ticketApi.list({
      page,
      page_size: pageSize,
      status: statusFilter,
      risk_level: riskFilter
    })
  });

  // 删除工单
  const deleteMutation = useMutation({
    mutationFn: ticketApi.delete,
    onSuccess: () => {
      message.success('删除成功');
      queryClient.invalidateQueries({ queryKey: ['tickets'] });
    }
  });

  // 更新工单
  const updateMutation = useMutation({
    mutationFn: ({ id, data }: any) => ticketApi.update(id, data),
    onSuccess: () => {
      message.success('更新成功');
      queryClient.invalidateQueries({ queryKey: ['tickets'] });
      setDrawerVisible(false);
    }
  });

  const columns: ColumnsType<Ticket> = [
    {
      title: '工单编号',
      dataIndex: 'ticket_id',
      key: 'ticket_id',
      width: 180,
      fixed: 'left',
      render: (text) => <Tag color="blue">{text}</Tag>
    },
    {
      title: '风险等级',
      dataIndex: 'risk_level',
      key: 'risk_level',
      width: 100,
      render: (level: RiskLevel) => (
        <Tag color={getRiskLevelColor(level)}>
          {level.toUpperCase()}
        </Tag>
      )
    },
    {
      title: '风险分数',
      dataIndex: 'risk_score',
      key: 'risk_score',
      width: 100,
      render: (score: number) => (
        <span style={{ 
          fontWeight: 'bold',
          color: score >= 80 ? '#ff4d4f' : score >= 50 ? '#faad14' : '#52c41a'
        }}>
          {score}
        </span>
      ),
      sorter: (a, b) => a.risk_score - b.risk_score
    },
    {
      title: '内容摘要',
      dataIndex: 'ai_summary',
      key: 'ai_summary',
      ellipsis: true,
      render: (text, record) => text || record.content.substring(0, 50) + '...'
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      width: 100,
      render: (status: TicketStatus) => (
        <Tag color={status === 'resolved' ? 'success' : 'processing'}>
          {getStatusText(status)}
        </Tag>
      )
    },
    {
      title: '处理人',
      dataIndex: 'assigned_to',
      key: 'assigned_to',
      width: 120,
      render: (text) => text || '-'
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 160,
      render: (text) => new Date(text).toLocaleString('zh-CN')
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      fixed: 'right',
      render: (_, record) => (
        <Space size="small">
          <Button 
            type="link" 
            size="small" 
            icon={<EyeOutlined />}
            onClick={() => {
              setSelectedTicket(record);
              setDrawerVisible(true);
            }}
          >
            查看
          </Button>
          <Button 
            type="link" 
            size="small" 
            danger
            icon={<DeleteOutlined />}
            onClick={() => {
              Modal.confirm({
                title: '确认删除',
                content: '确定要删除这个工单吗？',
                onOk: () => deleteMutation.mutate(record.ticket_id)
              });
            }}
          >
            删除
          </Button>
        </Space>
      )
    }
  ];

  return (
    <div style={{ padding: '24px' }}>
      <Card
        title="工单管理"
        extra={
          <Space>
            <Select
              placeholder="状态筛选"
              style={{ width: 120 }}
              allowClear
              onChange={setStatusFilter}
            >
              <Option value="pending">待处理</Option>
              <Option value="in_progress">处理中</Option>
              <Option value="resolved">已解决</Option>
              <Option value="closed">已关闭</Option>
            </Select>
            <Select
              placeholder="风险筛选"
              style={{ width: 120 }}
              allowClear
              onChange={setRiskFilter}
            >
              <Option value="high">高风险</Option>
              <Option value="medium">中风险</Option>
              <Option value="low">低风险</Option>
            </Select>
            <Button icon={<ReloadOutlined />} onClick={() => refetch()}>
              刷新
            </Button>
          </Space>
        }
      >
        <Table
          columns={columns}
          dataSource={data?.items || []}
          rowKey="id"
          loading={isLoading}
          scroll={{ x: 1400 }}
          pagination={{
            current: page,
            pageSize: pageSize,
            total: data?.total || 0,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条`,
            onChange: (page, size) => {
              setPage(page);
              setPageSize(size);
            }
          }}
        />
      </Card>

      {/* 工单详情抽屉 */}
      <Drawer
        title="工单详情"
        placement="right"
        width={720}
        open={drawerVisible}
        onClose={() => setDrawerVisible(false)}
      >
        {selectedTicket && (
          <Space direction="vertical" size="large" style={{ width: '100%' }}>
            <Descriptions bordered column={2}>
              <Descriptions.Item label="工单编号" span={2}>
                <Tag color="blue">{selectedTicket.ticket_id}</Tag>
              </Descriptions.Item>
              <Descriptions.Item label="风险等级">
                <Tag color={getRiskLevelColor(selectedTicket.risk_level)}>
                  {selectedTicket.risk_level.toUpperCase()}
                </Tag>
              </Descriptions.Item>
              <Descriptions.Item label="风险分数">
                {selectedTicket.risk_score}
              </Descriptions.Item>
              <Descriptions.Item label="投诉内容" span={2}>
                {selectedTicket.content}
              </Descriptions.Item>
              {selectedTicket.ai_summary && (
                <Descriptions.Item label="AI摘要" span={2}>
                  {selectedTicket.ai_summary}
                </Descriptions.Item>
              )}
              {selectedTicket.ai_analysis && (
                <Descriptions.Item label="风险分析" span={2}>
                  {selectedTicket.ai_analysis}
                </Descriptions.Item>
              )}
              {selectedTicket.matched_keywords && selectedTicket.matched_keywords.length > 0 && (
                <Descriptions.Item label="敏感词" span={2}>
                  <Space wrap>
                    {selectedTicket.matched_keywords.map((kw, idx) => (
                      <Tag key={idx} color="red">{kw.word}</Tag>
                    ))}
                  </Space>
                </Descriptions.Item>
              )}
            </Descriptions>

            <Form
              layout="vertical"
              onFinish={(values) => {
                updateMutation.mutate({
                  id: selectedTicket.ticket_id,
                  data: values
                });
              }}
            >
              <Form.Item label="状态" name="status">
                <Select>
                  <Option value="pending">待处理</Option>
                  <Option value="in_progress">处理中</Option>
                  <Option value="resolved">已解决</Option>
                  <Option value="closed">已关闭</Option>
                </Select>
              </Form.Item>
              <Form.Item label="处理人" name="assigned_to">
                <Input />
              </Form.Item>
              <Form.Item label="处理备注" name="handler_notes">
                <Input.TextArea rows={4} />
              </Form.Item>
              <Form.Item>
                <Button type="primary" htmlType="submit" block>
                  更新工单
                </Button>
              </Form.Item>
            </Form>
          </Space>
        )}
      </Drawer>
    </div>
  );
};

export default TicketList;
