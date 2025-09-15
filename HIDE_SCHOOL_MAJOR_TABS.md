# 隐藏学校和专业Tab页 - 修改说明

## 修改概述

根据需求，临时隐藏了前端主页中的"学校"和"专业"两个tab页，因为这两个页面中的数据还需要进一步人工处理。这些功能只是被隐藏，而不是删除，处理好数据后可以轻松重新启用。

## 修改的文件

### 1. `frontend/src/components/MainNavigation.tsx`

**修改内容：**
- 注释掉了 `tabItems` 数组中的"学校"和"专业"两个tab项
- 保留了所有代码，只是用注释包围，方便将来重新启用

**修改位置：**
- 第70-110行：注释掉了schools和majors的tab配置

### 2. `frontend/src/App.tsx`

**修改内容：**
- 注释掉了学校和专业相关的导航处理函数
- 注释掉了相关的路由处理case语句
- 将MainNavigation组件的回调函数改为空函数

**修改位置：**
- 第245-267行：注释掉了导航处理函数
- 第289-290行：将回调函数改为空函数
- 第362-422行：注释掉了相关的路由处理

## 隐藏的功能

### 被隐藏的Tab页：
1. **学校** - 学校信息浏览功能
2. **专业** - 专业信息浏览功能

### 被隐藏的页面：
1. `schools` - 学校列表页面
2. `majors` - 专业列表页面  
3. `school-majors` - 学校专业列表页面
4. `major-detail` - 专业详情页面

## 保留的功能

### 仍然可用的Tab页：
1. **留学分析** - 留学定位与选校规划系统
2. **霍兰德职业兴趣评估** - 职业兴趣测试

## 重新启用方法

当数据处理完成后，要重新启用学校和专业功能，只需要：

### 1. 恢复 `MainNavigation.tsx`
```typescript
// 取消注释第70-110行的代码
{
  key: 'schools',
  label: (
    <span>
      <BankOutlined />
      学校
    </span>
  ),
  children: (
    <div>
      <Card style={{ marginBottom: '24px' }}>
        <Title level={3}>学校信息浏览</Title>
        <Text type="secondary">
          浏览所有学校信息，了解各校专业设置和申请要求
        </Text>
      </Card>
      <SchoolList onSelectSchool={onSelectSchool} />
    </div>
  ),
},
{
  key: 'majors',
  label: (
    <span>
      <BookOutlined />
      专业
    </span>
  ),
  children: (
    <div>
      <Card style={{ marginBottom: '24px' }}>
        <Title level={3}>专业信息浏览</Title>
        <Text type="secondary">
          浏览所有专业信息，了解专业详情和申请要求
        </Text>
      </Card>
      <MajorList onSelectMajor={onSelectMajor} />
    </div>
  ),
},
```

### 2. 恢复 `App.tsx`
```typescript
// 取消注释第245-267行的导航处理函数
const handleNavigateToSchools = () => {
  updateAppState({
    currentStep: 'schools',
    selectedSchool: null,
    selectedMajorId: null
  });
};

const handleSelectSchool = (schoolName: string) => {
  updateAppState({
    currentStep: 'school-majors',
    selectedSchool: schoolName,
    selectedMajorId: null
  });
};

const handleSelectMajor = (majorId: string) => {
  updateAppState({
    currentStep: 'major-detail',
    selectedMajorId: majorId
  });
};

// 恢复第289-290行的回调函数
<MainNavigation
  onFormSubmit={handleFormSubmit}
  onSelectSchool={handleSelectSchool}
  onSelectMajor={handleSelectMajor}
/>

// 取消注释第362-422行的路由处理
case 'schools':
  return (
    <div>
      {appState.authState.isAuthenticated && (
        <UserDashboard />
      )}
      <SchoolList
        onSelectSchool={handleSelectSchool}
        onBack={handleBackToForm}
      />
    </div>
  );

case 'majors':
  return (
    <div>
      {appState.authState.isAuthenticated && (
        <UserDashboard />
      )}
      <MajorList
        onSelectMajor={handleSelectMajor}
        onBack={handleBackToForm}
      />
    </div>
  );

case 'school-majors':
  return (
    <div>
      {appState.authState.isAuthenticated && (
        <UserDashboard />
      )}
      <SchoolMajorList
        schoolName={appState.selectedSchool!}
        onSelectMajor={handleSelectMajor}
        onBack={handleNavigateToSchools}
        onBackToHome={handleBackToForm}
      />
    </div>
  );

case 'major-detail':
  return (
    <div>
      {appState.authState.isAuthenticated && (
        <UserDashboard />
      )}
      <MajorDetail
        majorId={appState.selectedMajorId!}
        onBack={() => {
          if (appState.selectedSchool) {
            updateAppState({ currentStep: 'school-majors' });
          } else {
            updateAppState({ currentStep: 'majors' });
          }
        }}
      />
    </div>
  );
```

## 验证

修改完成后，前端应用现在只显示两个tab页：
1. 留学分析
2. 霍兰德职业兴趣评估

学校和专业相关的功能已被完全隐藏，用户无法通过任何方式访问这些页面。

## 注意事项

1. 所有相关的组件文件（SchoolList.tsx、MajorList.tsx、SchoolMajorList.tsx、MajorDetail.tsx）都保持不变
2. 数据服务（majorDataService.ts）也保持不变
3. 样式文件（MajorComponents.css）也保持不变
4. 这样设计确保了将来重新启用时的便利性

## 修改日期

2025-09-13
