// Service Worker 自毁脚本（v2）
// 旧版导航页注册过「缓存优先」的 Service Worker，会把旧搜索页长期缓存在访客浏览器里。
// 本脚本的作用：让已经装过旧 SW 的浏览器自动注销它并清空全部缓存，之后不再拦截任何请求。
// 新版导航页不再注册 Service Worker，页面始终走网络最新内容。

self.addEventListener('install', () => {
  // 立即取代旧版 SW，不等待所有标签页关闭
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      // 清空本域下所有缓存（含旧版 jasenon-nav-v1.0.38）
      const names = await caches.keys();
      await Promise.all(names.map((name) => caches.delete(name)));

      // 注销自身
      await self.registration.unregister();

      // 让当前已打开的页面摆脱旧 SW 控制，重新从网络加载
      const clients = await self.clients.matchAll({ type: 'window' });
      for (const client of clients) {
        client.navigate(client.url).catch(() => {});
      }
    })()
  );
});

// 不注册 fetch 监听器：所有请求直接走网络
