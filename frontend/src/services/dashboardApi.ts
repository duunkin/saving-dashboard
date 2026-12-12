import { apiClient } from "./apiClient";
import type {
  BudgetCreatePayload,
  BudgetItem,
  CompoundSimulatePayload,
  CompoundSimulateResult,
  DashboardSummary,
} from "../types/finance";

export const dashboardApi = {
  async getSummary(params?: {
    month?: string;
    liquid_cash?: number;
  }): Promise<DashboardSummary> {
    const { data } = await apiClient.get<DashboardSummary>("/dashboard/summary", {
      params,
    });
    return data;
  },

  async simulateCompound(
    payload: CompoundSimulatePayload,
  ): Promise<CompoundSimulateResult> {
    const { data } = await apiClient.post<CompoundSimulateResult>(
      "/dashboard/simulate-compound",
      payload,
    );
    return data;
  },

  async listBudgets(month?: string): Promise<BudgetItem[]> {
    const { data } = await apiClient.get<BudgetItem[]>("/budgets", {
      params: month ? { month } : undefined,
    });
    return data;
  },

  async createBudget(payload: BudgetCreatePayload): Promise<BudgetItem> {
    const { data } = await apiClient.post<BudgetItem>("/budgets", payload);
    return data;
  },

  async removeBudget(budgetId: string): Promise<void> {
    await apiClient.delete(`/budgets/${budgetId}`);
  },
};