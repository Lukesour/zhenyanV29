import React from 'react';
import { Tabs, Card, Typography } from 'antd';
import {
  BankOutlined,
  BookOutlined,
  UserOutlined,
  ExperimentOutlined
} from '@ant-design/icons';
import UserForm from './UserForm';
import SchoolList from './SchoolList';
import MajorList from './MajorList';
import HollandAssessment from './HollandAssessment';
import { UserBackground } from '../services/api';
import './MajorComponents.css';

const { Title, Text } = Typography;

interface MainNavigationProps {
  onFormSubmit: (userBackground: UserBackground) => void;
  onSelectSchool: (schoolName: string) => void;
  onSelectMajor: (majorId: string) => void;
}

const MainNavigation: React.FC<MainNavigationProps> = ({
  onFormSubmit,
  onSelectSchool,
  onSelectMajor
}) => {
  const tabItems = [
    {
      key: 'analysis',
      label: (
        <span>
          <UserOutlined />
          留学分析
        </span>
      ),
      children: (
        <div>
          <Card style={{ marginBottom: '24px' }}>
            <Title level={3}>留学定位与选校规划系统</Title>
            <Text type="secondary">
              基于您的个人背景，为您提供个性化的留学申请分析和选校建议
            </Text>
          </Card>
          <UserForm onSubmit={onFormSubmit} />
        </div>
      ),
    },
    {
      key: 'holland',
      label: (
        <span>
          <ExperimentOutlined />
          霍兰德职业兴趣评估
        </span>
      ),
      children: (
        <div>
          <Card style={{ marginBottom: '24px' }}>
            <Title level={3}>霍兰德职业兴趣评估</Title>
            <Text type="secondary">
              基于著名的霍兰德职业兴趣理论，帮助您探索自己的兴趣、能力和个性，找到适合的职业方向
            </Text>
          </Card>
          <HollandAssessment />
        </div>
      ),
    },
    // 临时隐藏"学校"和"专业"tab页，等数据处理完成后重新启用
    // {
    //   key: 'schools',
    //   label: (
    //     <span>
    //       <BankOutlined />
    //       学校
    //     </span>
    //   ),
    //   children: (
    //     <div>
    //       <Card style={{ marginBottom: '24px' }}>
    //         <Title level={3}>学校信息浏览</Title>
    //         <Text type="secondary">
    //           浏览所有学校信息，了解各校专业设置和申请要求
    //         </Text>
    //       </Card>
    //       <SchoolList onSelectSchool={onSelectSchool} />
    //     </div>
    //   ),
    // },
    // {
    //   key: 'majors',
    //   label: (
    //     <span>
    //       <BookOutlined />
    //       专业
    //     </span>
    //   ),
    //   children: (
    //     <div>
    //       <Card style={{ marginBottom: '24px' }}>
    //         <Title level={3}>专业信息浏览</Title>
    //         <Text type="secondary">
    //           浏览所有专业信息，了解专业详情和申请要求
    //         </Text>
    //       </Card>
    //       <MajorList onSelectMajor={onSelectMajor} />
    //     </div>
    //   ),
    // },
  ];

  return (
    <div style={{ padding: '24px', maxWidth: '1400px', margin: '0 auto' }}>
      <div className="main-navigation">
        <Tabs
          defaultActiveKey="analysis"
          items={tabItems}
          size="large"
          tabBarStyle={{
            marginBottom: '24px',
            borderBottom: '2px solid #f0f0f0'
          }}
        />
      </div>
    </div>
  );
};

export default MainNavigation;
