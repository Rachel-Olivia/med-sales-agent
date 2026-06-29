App({
  globalData: {
    apiBaseUrl: "http://127.0.0.1:8000",
    useAgent: true
  },

  onLaunch() {
    const savedUrl = wx.getStorageSync("apiBaseUrl");
    if (savedUrl) {
      this.globalData.apiBaseUrl = savedUrl;
    }

    const useAgent = wx.getStorageSync("useAgent");
    if (typeof useAgent === "boolean") {
      this.globalData.useAgent = useAgent;
    }
  }
});
