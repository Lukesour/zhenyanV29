// 获取API基础URL
export const getApiBaseUrl = (): string => {
  // 优先使用环境变量
  if (process.env.REACT_APP_API_URL) {
    return process.env.REACT_APP_API_URL;
  }

  // 在浏览器环境中进行动态检测
  if (typeof window !== 'undefined') {
    // 如果在生产环境（通过Cloudflare访问）
    if (window.location.hostname === 'zhenyan.asia' || window.location.hostname === 'www.zhenyan.asia') {
      return 'https://api.zhenyan.asia';
    }

    // 如果在 Cloudflare Pages 预览环境或其他生产环境，使用 Fly.io 后端
    if (window.location.hostname.includes('.pages.dev') ||
        window.location.hostname !== 'localhost' &&
        window.location.hostname !== '127.0.0.1') {
      return 'https://zhenyan-backend.fly.dev';
    }
  }

  // 默认开发环境
  return 'http://localhost:8000';
};