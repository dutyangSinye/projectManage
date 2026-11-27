/** 统一请求头与鉴权失效处理（从 App.vue 抽取）。
 *
 * 采用依赖注入方式传入当前鉴权状态，避免在公共层直接依赖组件内部 ref。
 */

export interface ApiAuthState {
  accessToken: string;
  mode: "mock" | "app";
  activeUserId: number;
}

export interface ApiClientHooks {
  getAuthState: () => ApiAuthState;
  onUnauthorized: (status: number) => void;
}

let hooks: ApiClientHooks | null = null;

export const configureApiClient = (nextHooks: ApiClientHooks) => {
  hooks = nextHooks;
};

export const authHeaders = (initial?: HeadersInit) => {
  const headers = new Headers(initial);
  const state = hooks?.getAuthState();
  if (state?.accessToken) {
    headers.set("Authorization", `Bearer ${state.accessToken}`);
    headers.set("X-Xinye-Session", state.accessToken);
  }
  if (state?.mode === "mock") {
    headers.set("X-Demo-User-Id", String(state.activeUserId));
  }
  return headers;
};

export const clearAuthOnUnauthorized = (status: number) => {
  if (status !== 401) return;
  hooks?.onUnauthorized(status);
};

export const requestJson = async <T>(
  url: string,
  options?: RequestInit,
  translateError?: (message: string) => string,
): Promise<T> => {
  const headers = authHeaders(options?.headers);
  if (options?.body instanceof FormData) {
    headers.delete("Content-Type");
  } else {
    headers.set("Content-Type", "application/json");
  }
  const response = await fetch(url, { ...options, headers, credentials: "include" });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    if (response.status === 401 && body.detail === "AUTH_REQUIRED") {
      clearAuthOnUnauthorized(response.status);
    }
    const detail = body.detail;
    const readableDetail = Array.isArray(detail)
      ? detail
          .map((item) =>
            translateError?.(item?.msg || item?.message || JSON.stringify(item)) ??
            item?.msg ??
            item?.message ??
            JSON.stringify(item),
          )
          .join("；")
      : detail;
    const message =
      typeof readableDetail === "string"
        ? translateError?.(readableDetail) ?? readableDetail
        : JSON.stringify(readableDetail ?? `请求失败（${response.status}）`);
    throw new Error(message);
  }
  return response.status === 204 ? (undefined as T) : response.json();
};
