let shortcutLock = false;
let shortcutLockTimer: number | null = null;

function releaseLock() {
  shortcutLock = false;
  if (shortcutLockTimer) {
    clearTimeout(shortcutLockTimer);
    shortcutLockTimer = null;
  }
}

export async function withShortcutLock(fn: () => Promise<void> | void, timeout: number | null = null) {
  try {
    if (shortcutLock) return;
    shortcutLock = true;
    if (timeout !== null) {
      shortcutLockTimer = window.setTimeout(releaseLock, timeout);
    }
    const result = fn();
    if (result && typeof (result as any).then === "function") {
      await result;
    }
  } finally {
    releaseLock();
  }
}
