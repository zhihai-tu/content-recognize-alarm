import React, { useState } from 'react';
import { BrowserRouter, Routes, Route, Link, Navigate } from 'react-router-dom';
import { Layout, Menu, notification } from 'antd';
import type { MenuProps } from 'antd';
import {
  DashboardOutlined,
  FileTextOutlined,
  PlusOutlined,
  BellOutlined,
  SettingOutlined
} from '@ant-design/icons';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useWebSocket } from '@/hooks/useWebSocket';

import Dashboard from '@/pages/Dashboard';
import CreateTicket from '@/pages/CreateTicket';
import TicketList from '@/pages/TicketList';

const { Header, Sider, Content } = Layout;

// 创建 QueryClient
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      refetchOnWindowFocus: false,
      retry: 1
    }
  }
});

type MenuItem = Required<MenuProps>['items'][number];

const menuItems: MenuItem[] = [
  {
    key: '/',
    icon: <DashboardOutlined />,
    label: <Link to="/">数据看板</Link>
  },
  {
    key: '/create',
    icon: <PlusOutlined />,
    label: <Link to="/create">提交投诉</Link>
  },
  {
    key: '/tickets',
    icon: <FileTextOutlined />,
    label: <Link to="/tickets">工单管理</Link>
  }
];

const MainLayout: React.FC = () => {
  const [collapsed, setCollapsed] = useState(false);
  const [api, contextHolder] = notification.useNotification();

  // WebSocket 连接，接收实时预警
  useWebSocket((alertData) => {
    api.warning({
      message: alertData.title,
      description: (
        <div>
          <p><strong>工单编号：</strong>{alertData.ticket_id}</p>
          <p><strong>风险等级：</strong>{alertData.risk_level_display}</p>
          <p><strong>摘要：</strong>{alertData.summary}</p>
          {alertData.keywords && (
            <p><strong>敏感词：</strong>{alertData.keywords}</p>
          )}
        </div>
      ),
      placement: 'topRight',
      duration: 10,
      icon: <BellOutlined style={{ color: '#ff4d4f' }} />
    });
  });

  return (
    <Layout style={{ minHeight: '100vh' }}>
      {contextHolder}
      <Sider 
        collapsible 
        collapsed={collapsed} 
        onCollapse={setCollapsed}
        style={{
          overflow: 'auto',
          height: '100vh',
          position: 'fixed',
          left: 0,
          top: 0,
          bottom: 0
        }}
      >
        <div style={{ 
          height: 32, 
          margin: 16, 
          background: 'rgba(255, 255, 255, 0.2)',
          borderRadius: 6,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: '#fff',
          fontWeight: 'bold'
        }}>
          {!collapsed ? '敏感内容预警' : 'SCD'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          defaultSelectedKeys={['/']}
          items={menuItems}
        />
      </Sider>
      <Layout style={{ marginLeft: collapsed ? 80 : 200, transition: 'all 0.2s' }}>
        <Header style={{ 
          padding: '0 24px', 
          background: '#fff',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
        }}>
          <h1 style={{ margin: 0, fontSize: 20 }}>
            敏感内容识别与预警系统
          </h1>
          <div>
            <BellOutlined style={{ fontSize: 18, marginRight: 16, cursor: 'pointer' }} />
            <SettingOutlined style={{ fontSize: 18, cursor: 'pointer' }} />
          </div>
        </Header>
        <Content style={{ 
          margin: '16px',
          overflow: 'initial',
          background: '#f0f2f5'
        }}>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/create" element={<CreateTicket />} />
            <Route path="/tickets" element={<TicketList />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
};

const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <MainLayout />
      </BrowserRouter>
    </QueryClientProvider>
  );
};

export default App;
