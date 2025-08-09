import { Store, useStore } from "@tanstack/react-store";
import { LOCAL_STORAGE_APP_SETTINGS_KEY } from "@/config/constants.ts";
import { type AppConfig, configSchema, defaultConfig } from "@/config/schema.ts";
import { safeParseJsonString } from "@/lib/parse.ts";

const store = (() => {
  const storageValue = localStorage.getItem(LOCAL_STORAGE_APP_SETTINGS_KEY);
  if (storageValue === null) return new Store(defaultConfig);
  try {
    const config = configSchema.parse(safeParseJsonString(storageValue, {} as AppConfig));
    return new Store(config);
  } catch (err) {
    console.warn("invalid config, use default config instead", err);
    return new Store(defaultConfig);
  }
})();

export function getConfig(): AppConfig {
  return store.state;
}

export function setConfig(config: AppConfig) {
  store.setState(config);
}

export function useSetting<T>(selector: (config: AppConfig) => T) {
  return useStore(store, selector);
}

// 返回最新配置，然后订阅其变化，注意没有返回取消回调的方法
export function watchSettings(callback: (config: AppConfig) => void): AppConfig {
  store.subscribe((state) => {
    callback(state.currentVal);
  });
  return store.state;
}

// 订阅数据变化持久化，但是需要注意，其他方式修改状态，是不能触发的
store.subscribe((state) => {
  console.info("settings changed", state.currentVal);
  localStorage.setItem(LOCAL_STORAGE_APP_SETTINGS_KEY, JSON.stringify(state.currentVal));
});

window.addEventListener("storage", (ev) => {
  if (ev.key === LOCAL_STORAGE_APP_SETTINGS_KEY) {
    console.info("other window touch settings changed", ev.newValue);
    const result = configSchema.safeParse(safeParseJsonString(ev.newValue, {} as AppConfig));
    if (result.success) {
      console.info("other window touch update settings", result.data);
      store.setState(result.data);
    }
  }
});
