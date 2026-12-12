import { apiClient } from "./apiClient";
import type {
  Transaction,
  TransactionCreatePayload,
  TransactionQueryParams,
} from "../types/finance";

export const transactionApi = {
  async list(params?: TransactionQueryParams): Promise<Transaction[]> {
    const { data } = await apiClient.get<Transaction[]>("/transactions", {
      params,
    });
    return data;
  },

  async create(payload: TransactionCreatePayload): Promise<Transaction> {
    const { data } = await apiClient.post<Transaction>("/transactions", payload);
    return data;
  },

  async remove(transactionId: string): Promise<void> {
    await apiClient.delete(`/transactions/${transactionId}`);
  },
};