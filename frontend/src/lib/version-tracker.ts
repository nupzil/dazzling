import NProgress from "nprogress";

export type LoadToken = {
  version: number;
  loaded(): void;
  isLoading(): boolean;
  isLatest(): boolean;
};

export type Tracker = {
  isLoading(): boolean;
  isLatest(version: number): boolean;
  next(useProgress?: boolean): LoadToken;
};

// NProgress 是带计数器的，所以需要进度条时就传 true 就行了，不用考虑多实例问题
export function createRequestTracker(): Tracker {
  let pending = 0;
  let sequence = 1;
  return {
    next(useProgress: boolean = false): LoadToken {
      pending++;
      sequence++;
      let isLoading = true;
      const localVersion = sequence;
      if (useProgress) NProgress.start();
      return {
        version: localVersion,
        isLoading: () => isLoading,
        isLatest: () => localVersion === sequence,
        loaded() {
          if (!isLoading) return;
          pending--;
          isLoading = false;
          if (useProgress) NProgress.done();
        },
      };
    },
    isLatest(localVersion: number): boolean {
      return localVersion === sequence;
    },
    isLoading(): boolean {
      return pending > 0;
    },
  };
}

export function withLoadingProgress<T = void>(fn: () => Promise<T>): Promise<T> {
  NProgress.start();
  return fn().finally(() => {
    NProgress.done();
  });
}
