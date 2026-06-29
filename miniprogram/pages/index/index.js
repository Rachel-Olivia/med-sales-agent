const { requestChat, checkHealth } = require("../../utils/api");

const WELCOME_MESSAGE = {
  id: "welcome",
  role: "assistant",
  content:
    "你好！我是医疗销售助理，可以帮你筛选符合条件的欧洲医院。\n\n" +
    "例如：拥有腹腔镜机器人、预算超过100万欧元、年手术量大于5000台。",
  mode: ""
};

Page({
  data: {
    messages: [WELCOME_MESSAGE],
    inputValue: "",
    loading: false,
    scrollIntoView: "",
    quickQuestions: [
      "预算超过100万欧元、年手术量大于5000台",
      "有腹腔镜机器人且预算超过800万",
      "年手术量大于6000台的医院"
    ],
    showSettings: false,
    apiBaseUrl: "",
    useAgent: true,
    serverStatus: "",
    serverOnline: false
  },

  messageId: 1,

  onLoad() {
    const app = getApp();
    this.setData({
      apiBaseUrl: app.globalData.apiBaseUrl,
      useAgent: app.globalData.useAgent
    });
    this.checkServer();
  },

  onInput(e) {
    this.setData({ inputValue: e.detail.value });
  },

  onQuickQuestion(e) {
    const question = e.currentTarget.dataset.question;
    this.setData({ inputValue: question }, () => {
      this.onSend();
    });
  },

  toggleSettings() {
    this.setData({ showSettings: !this.data.showSettings });
  },

  onApiUrlInput(e) {
    this.setData({ apiBaseUrl: e.detail.value });
  },

  onAgentToggle(e) {
    this.setData({ useAgent: e.detail.value });
  },

  saveSettings() {
    const app = getApp();
    const apiBaseUrl = this.data.apiBaseUrl.trim() || "http://127.0.0.1:8000";

    app.globalData.apiBaseUrl = apiBaseUrl;
    app.globalData.useAgent = this.data.useAgent;
    wx.setStorageSync("apiBaseUrl", apiBaseUrl);
    wx.setStorageSync("useAgent", this.data.useAgent);

    this.setData({ apiBaseUrl });
    this.checkServer();
    wx.showToast({ title: "设置已保存", icon: "success" });
  },

  checkServer() {
    checkHealth()
      .then((data) => {
        const status = data.has_api_key
          ? "服务在线 · 已配置 Gemini API"
          : "服务在线 · 未配置 API Key（可关闭 Agent 模式）";
        this.setData({ serverStatus: status, serverOnline: true });
      })
      .catch(() => {
        this.setData({
          serverStatus: "无法连接后端，请检查 API 地址",
          serverOnline: false
        });
      });
  },

  onSend() {
    const question = this.data.inputValue.trim();
    if (!question || this.data.loading) {
      return;
    }

    const userMessage = {
      id: `user-${this.messageId++}`,
      role: "user",
      content: question
    };

    this.setData({
      messages: [...this.data.messages, userMessage],
      inputValue: "",
      loading: true,
      scrollIntoView: "msg-loading"
    });

    const app = getApp();

    requestChat(question, app.globalData.useAgent)
      .then((data) => {
        const assistantMessage = {
          id: `assistant-${this.messageId++}`,
          role: "assistant",
          content: data.answer,
          mode: data.mode === "agent" ? "AI Agent" : "本地筛选"
        };

        this.setData({
          messages: [...this.data.messages, assistantMessage],
          loading: false,
          scrollIntoView: `msg-${assistantMessage.id}`
        });
      })
      .catch((error) => {
        const assistantMessage = {
          id: `assistant-${this.messageId++}`,
          role: "assistant",
          content: `抱歉，查询失败：${error.message}`,
          mode: ""
        };

        this.setData({
          messages: [...this.data.messages, assistantMessage],
          loading: false,
          scrollIntoView: `msg-${assistantMessage.id}`
        });
      });
  }
});
