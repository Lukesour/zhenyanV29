import React, { useState, useCallback, useEffect } from 'react';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import UserForm from './components/UserForm';
import AnalysisReport from './components/AnalysisReport';
import ProgressDisplay from './components/ProgressDisplay';
import ErrorDisplay from './components/ErrorDisplay';
import AuthForm from './components/AuthForm';
import UserDashboard from './components/UserDashboard';
import SystemTest from './components/SystemTest';
import EmailVerificationDemo from './components/EmailVerificationDemo';
import DebugPanel from './components/DebugPanel';
import SchoolList from './components/SchoolList';
import SchoolMajorList from './components/SchoolMajorList';
import MajorList from './components/MajorList';
import MajorDetail from './components/MajorDetail';
import MainNavigation from './components/MainNavigation';
import authService, { UserInfo, AuthState } from './services/authService';
import { UserBackground, AnalysisReport as AnalysisReportType } from './services/api';
import './App.css';

// 应用状态枚举
type AppState = 'auth' | 'form' | 'progress' | 'report' | 'error' | 'schools' | 'majors' | 'school-majors' | 'major-detail';

// 统一的状态接口
interface AppStateData {
  currentStep: AppState;
  analysisReport: AnalysisReportType | null;
  isLoading: boolean;
  isProgressActive: boolean;
  errorMessage: string;
  userBackground: UserBackground | null;
  authState: AuthState;
  // 新增：学校和专业相关状态
  selectedSchool: string | null;
  selectedMajorId: string | null;
}

function App() {
  // 统一的状态管理
  const [appState, setAppState] = useState<AppStateData>({
    currentStep: 'form', // 默认显示表单
    analysisReport: null,
    isLoading: false,
    isProgressActive: false,
    errorMessage: '',
    userBackground: null,
    authState: authService.getAuthState(),
    selectedSchool: null,
    selectedMajorId: null
  });

  // 状态更新函数
  const updateAppState = useCallback((updates: Partial<AppStateData>) => {
    console.log('updateAppState called with:', updates);
    setAppState(prev => {
      const newState = { ...prev, ...updates };
      console.log('App state updated from:', prev.currentStep, 'to:', newState.currentStep);
      return newState;
    });
  }, []);

  // 监听认证状态变化
  useEffect(() => {
    const handleAuthStateChange = (newAuthState: AuthState) => {
      console.log('Auth state changed:', newAuthState);

      // 使用 setAppState 的函数形式来获取最新的状态
      setAppState(prevState => {
        console.log('Current step when auth changed:', prevState.currentStep);

        // 如果当前在进度页面或报告页面，不要重置状态
        if (prevState.currentStep === 'progress' || prevState.currentStep === 'report') {
          console.log('Skipping state change because user is in progress/report');
          return {
            ...prevState,
            authState: newAuthState
          };
        }

        // 只更新认证状态，不强制改变当前步骤
        return {
          ...prevState,
          authState: newAuthState
        };
      });
    };

    authService.addListener(handleAuthStateChange);

    // 初始化时检查认证状态
    const initialAuthState = authService.getAuthState();
    console.log('Initial auth state:', initialAuthState);
    updateAppState({
      authState: initialAuthState,
      currentStep: 'form' // 始终显示表单，让用户点击分析时再检查认证
    });

    return () => {
      authService.removeListener(handleAuthStateChange);
    };
  }, [updateAppState]);

  // 状态验证函数（保留以备将来使用）
  // const validateStateTransition = useCallback((fromState: AppState, toState: AppState): boolean => {
  //   const validTransitions: Record<AppState, AppState[]> = {
  //     form: ['verification', 'error'],
  //     verification: ['progress', 'error', 'form'],
  //     progress: ['report', 'error', 'form'],
  //     report: ['form'],
  //     error: ['form']
  //   };
  //   
  //   return validTransitions[fromState]?.includes(toState) || false;
  // }, []);



  // 状态转换函数（保留以备将来使用）
  // const transitionToState = useCallback((newStep: AppState, additionalUpdates?: Partial<AppStateData>) => {
  //   if (!validateStateTransition(appState.currentStep, newStep)) {
  //     console.error(`Invalid state transition from ${appState.currentStep} to ${newStep}`);
  //     return;
  //     }
  //   
  //   const updates: Partial<AppStateData> = {
  //     currentStep: newStep,
  //     ...additionalUpdates
  //   };
  //   
  //   updateAppState(updates);
  // }, [appState.currentStep, validateStateTransition, updateAppState]);

  // 认证成功处理
  const handleAuthSuccess = async (userInfo: UserInfo, passedUserBackground?: UserBackground | null) => {
    console.log('User authenticated:', userInfo);
    console.log('Passed userBackground:', passedUserBackground);
    console.log('Current appState userBackground:', appState.userBackground);

    // 更新认证状态
    const newAuthState = authService.getAuthState();

    // 优先使用传递的userBackground，然后是appState中的userBackground
    const currentUserBackground = passedUserBackground || appState.userBackground;

    // 如果有保存的用户背景数据，登录后直接开始分析
    if (currentUserBackground) {
      console.log('有用户背景数据，跳转到进度页面:', currentUserBackground);

      // 使用 setTimeout 确保状态更新不会被其他逻辑覆盖
      setTimeout(() => {
        console.log('Delayed state update to progress page');
        updateAppState({
          currentStep: 'progress',
          isProgressActive: true,
          isLoading: true,
          authState: newAuthState,
          userBackground: currentUserBackground // 确保userBackground不会丢失
        });
      }, 100);
      // ProgressDisplay 组件会自动开始分析
    } else {
      console.log('没有用户背景数据，回到表单页面');
      // 否则回到表单页面，如果用户有个人信息，会自动填入表单
      updateAppState({
        currentStep: 'form',
        authState: newAuthState
      });
    }
  };

  // 注意：分析逻辑现在由 ProgressDisplay 组件处理

  // 注意：退出登录功能现在直接在 UserDashboard 组件中处理
  // 这里保留 handleLogout 函数以备将来需要时使用
  // const handleLogout = async () => {
  //   console.log('App.tsx: handleLogout 被调用'); // 调试日志
  //   try {
  //     await authService.logout();
  //     updateAppState({
  //       currentStep: 'auth',
  //       authState: authService.getAuthState(),
  //       analysisReport: null,
  //       userBackground: null,
  //       errorMessage: ''
  //     });
  //   } catch (error) {
  //     console.error('App.tsx: 退出登录失败:', error);
  //     updateAppState({
  //       currentStep: 'auth',
  //       authState: authService.getAuthState(),
  //       analysisReport: null,
  //       userBackground: null,
  //       errorMessage: ''
  //     });
  //   }
  // };

  const handleFormSubmit = async (userBackground: UserBackground) => {
    console.log('handleFormSubmit called with:', userBackground);
    console.log('Current auth state:', appState.authState.isAuthenticated);

    // 检查用户是否已认证
    if (!appState.authState.isAuthenticated) {
      console.log('User not authenticated, saving userBackground and redirecting to auth');
      // 保存用户背景数据，登录后继续分析
      updateAppState({
        currentStep: 'auth',
        userBackground: userBackground,
        errorMessage: ''
      });
      return;
    }

    // 开始加载状态
    updateAppState({
      userBackground,
      isLoading: true,
      currentStep: 'progress',
      isProgressActive: true
    });

    // ProgressDisplay 组件会自动开始分析
  };

  const handleBackToForm = () => {
    // 重置所有状态，回到表单
    updateAppState({
      currentStep: 'form',
      analysisReport: null,
      isLoading: false,
      isProgressActive: false,
      errorMessage: '',
      userBackground: null
    });
  };

  const handleRetry = () => {
    // 重试分析
    if (appState.userBackground) {
      handleFormSubmit(appState.userBackground);
    }
  };

  // 临时注释掉学校和专业相关的导航处理函数
  // const handleNavigateToSchools = () => {
  //   updateAppState({
  //     currentStep: 'schools',
  //     selectedSchool: null,
  //     selectedMajorId: null
  //   });
  // };

  // const handleSelectSchool = (schoolName: string) => {
  //   updateAppState({
  //     currentStep: 'school-majors',
  //     selectedSchool: schoolName,
  //     selectedMajorId: null
  //   });
  // };

  // const handleSelectMajor = (majorId: string) => {
  //   updateAppState({
  //     currentStep: 'major-detail',
  //     selectedMajorId: majorId
  //   });
  // };

  // 渲染当前状态对应的组件
  const renderCurrentStep = () => {
    switch (appState.currentStep) {
      case 'auth':
        return (
          <AuthForm
            onAuthSuccess={handleAuthSuccess}
            onBackToForm={handleBackToForm}
            userBackground={appState.userBackground}
          />
        );

      case 'form':
        return (
          <div>
            {appState.authState.isAuthenticated && (
              <UserDashboard />
            )}
            <MainNavigation
              onFormSubmit={handleFormSubmit}
              onSelectSchool={() => {}} // 临时空函数，因为学校功能已隐藏
              onSelectMajor={() => {}}  // 临时空函数，因为专业功能已隐藏
            />
          </div>
        );

      case 'progress':
        // 确保有用户背景数据才显示进度页面
        if (!appState.userBackground) {
          console.error('Progress page accessed without userBackground, redirecting to form');
          updateAppState({ currentStep: 'form' });
          return (
            <div>
              {appState.authState.isAuthenticated && (
                <UserDashboard />
              )}
              <UserForm onSubmit={handleFormSubmit} />
            </div>
          );
        }

        return (
          <div>
            <UserDashboard />
            <ProgressDisplay
              isActive={appState.isProgressActive}
              userBackground={appState.userBackground}
              onComplete={(result) => {
                // 进度完成后自动转换到报告状态
                updateAppState({
                  currentStep: 'report',
                  analysisReport: result,
                  isLoading: false,
                  isProgressActive: false
                });
              }}
              onError={(error) => {
                // 处理分析错误
                console.error('ProgressDisplay error:', error);
                updateAppState({
                  currentStep: 'error',
                  errorMessage: error,
                  isLoading: false,
                  isProgressActive: false
                });
              }}
            />
          </div>
        );

      case 'report':
        return (
          <div>
            <UserDashboard />
            <AnalysisReport
              report={appState.analysisReport!}
              onBackToForm={handleBackToForm}
            />
          </div>
        );

      case 'error':
        return (
          <div>
            <UserDashboard />
            <ErrorDisplay
              errorMessage={appState.errorMessage}
              onRetry={handleRetry}
              onBackToForm={handleBackToForm}
            />
          </div>
        );

      // 临时隐藏学校和专业相关页面，等数据处理完成后重新启用
      // case 'schools':
      //   return (
      //     <div>
      //       {appState.authState.isAuthenticated && (
      //         <UserDashboard />
      //       )}
      //       <SchoolList
      //         onSelectSchool={handleSelectSchool}
      //         onBack={handleBackToForm}
      //       />
      //     </div>
      //   );

      // case 'majors':
      //   return (
      //     <div>
      //       {appState.authState.isAuthenticated && (
      //         <UserDashboard />
      //       )}
      //       <MajorList
      //         onSelectMajor={handleSelectMajor}
      //         onBack={handleBackToForm}
      //       />
      //     </div>
      //   );

      // case 'school-majors':
      //   return (
      //     <div>
      //       {appState.authState.isAuthenticated && (
      //         <UserDashboard />
      //       )}
      //       <SchoolMajorList
      //         schoolName={appState.selectedSchool!}
      //         onSelectMajor={handleSelectMajor}
      //         onBack={handleNavigateToSchools}
      //         onBackToHome={handleBackToForm}
      //       />
      //     </div>
      //   );

      // case 'major-detail':
      //   return (
      //     <div>
      //       {appState.authState.isAuthenticated && (
      //         <UserDashboard />
      //       )}
      //       <MajorDetail
      //         majorId={appState.selectedMajorId!}
      //         onBack={() => {
      //           // 根据之前的状态决定返回到哪里
      //           if (appState.selectedSchool) {
      //             updateAppState({ currentStep: 'school-majors' });
      //           } else {
      //             updateAppState({ currentStep: 'majors' });
      //           }
      //         }}
      //       />
      //     </div>
      //   );

      default:
        return (
          <AuthForm
            onAuthSuccess={handleAuthSuccess}
            onBackToForm={handleBackToForm}
            userBackground={appState.userBackground}
          />
        );
    }
  };

  // 检查URL参数决定显示哪个页面
  const urlParams = new URLSearchParams(window.location.search);
  const showTestPage = urlParams.get('test') === 'true';
  const showEmailDemo = urlParams.get('email-demo') === 'true';
  const showDebug = urlParams.get('debug') === 'true';

  return (
    <ConfigProvider locale={zhCN}>
      <div className="App">
        {showTestPage ? <SystemTest /> :
         showEmailDemo ? <EmailVerificationDemo /> :
         renderCurrentStep()}

        {/* 调试面板 */}
        <DebugPanel visible={showDebug} />
      </div>
    </ConfigProvider>
  );
}

export default App;
