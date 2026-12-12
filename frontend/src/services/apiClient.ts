import axios, { AxiosError } from "axios";
import type { InternalAxiosRequestConfig } from "axios";

import { auth } from "../config/firebase";

interface RetryableRequestConfig extends InternalAxiosRequestConfig {
  _retry?: boolean;
}

interface FastApiErrorBody {
  error_code?: string;
  detail?: string | Array<{ msg?: string }>;
}

export const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000/api/v1",
  timeout: 15_000,
  headers: {
    "Content-Type": "application/json",
  },
});

apiClient.interceptors.request.use(async (config) => {
  const user = auth.currentUser;
  if (user) {
    const token = await user.getIdToken();
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error: AxiosError<FastApiErrorBody>) => {
    const originalRequest = error.config as RetryableRequestConfig | undefined;

    if (
      error.response?.status === 401 &&
      originalRequest &&
      !originalRequest._retry &&
      auth.currentUser
    ) {
      originalRequest._retry = true;
      const freshToken = await auth.currentUser.getIdToken(true);
      originalRequest.headers.Authorization = `Bearer ${freshToken}`;
      return apiClient(originalRequest);
    }

    return Promise.reject(error);
  },
);

export function getApiErrorMessage(err: unknown): string {
  if (axios.isAxiosError<FastApiErrorBody>(err)) {
    const detail = err.response?.data?.detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail) && detail[0]?.msg) return detail[0].msg;
    if (err.code === "ERR_NETWORK") {
      return "Không kết nối được tới Backend API. Hãy kiểm tra Uvicorn đang chạy ở cổng 8000.";
    }
    return err.message;
  }
  if (err instanceof Error) return err.message;
  return "Đã xảy ra lỗi không xác định.";
}