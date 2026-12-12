import { apiClient } from "./apiClient";
import type { GoalCreatePayload, GoalStatus, SavingGoal } from "../types/finance";

export const goalApi = {
  async list(status?: GoalStatus): Promise<SavingGoal[]> {
    const { data } = await apiClient.get<SavingGoal[]>("/goals", {
      params: status ? { status } : undefined,
    });
    return data;
  },

  async create(payload: GoalCreatePayload): Promise<SavingGoal> {
    const { data } = await apiClient.post<SavingGoal>("/goals", payload);
    return data;
  },

  async remove(goalId: string): Promise<void> {
    await apiClient.delete(`/goals/${goalId}`);
  },
};