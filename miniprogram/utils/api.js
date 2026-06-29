const app = getApp();

function requestChat(question, useAgent) {
  const baseUrl = app.globalData.apiBaseUrl.replace(/\/$/, "");

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${baseUrl}/api/chat`,
      method: "POST",
      header: {
        "content-type": "application/json"
      },
      data: {
        question,
        use_agent: useAgent
      },
      timeout: 60000,
      success(res) {
        if (res.statusCode >= 200 && res.statusCode < 300 && res.data && res.data.answer) {
          resolve(res.data);
          return;
        }

        const detail = (res.data && res.data.detail) || "请求失败，请稍后重试";
        reject(new Error(detail));
      },
      fail(err) {
        reject(new Error(err.errMsg || "网络连接失败"));
      }
    });
  });
}

function checkHealth() {
  const baseUrl = app.globalData.apiBaseUrl.replace(/\/$/, "");

  return new Promise((resolve, reject) => {
    wx.request({
      url: `${baseUrl}/health`,
      method: "GET",
      timeout: 10000,
      success(res) {
        if (res.statusCode === 200) {
          resolve(res.data);
          return;
        }
        reject(new Error("服务不可用"));
      },
      fail(err) {
        reject(new Error(err.errMsg || "无法连接服务器"));
      }
    });
  });
}

module.exports = {
  requestChat,
  checkHealth
};
