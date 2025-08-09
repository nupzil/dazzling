export function safeParseJsonString<T>(text: string | undefined | null, defaultValue: T): T {
  try {
    if (typeof text !== "string") return defaultValue;
    return JSON.parse(text);
  } catch (err) {
    console.warn("safeParseJsonString error: ", err, "text: ", text);
    return defaultValue;
  }
}

`
增加了app目录了，还剩下面的


media-actions.ts  
petstore.ts  
fetcher.ts    

我将这三个文件提出来放在 /src/api 目录如何，



`;
