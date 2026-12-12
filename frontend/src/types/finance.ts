export interface UserProfile {
  uid: string;
  email: string | null;
  name: string | null;
  picture: string | null;
  email_verified: boolean;
}

export type GoalStatus = "active" | "completed" | "archived";

export interface SavingGoal {
  id: string;
  name: string;
  target_amount: number;
  current_amount: number;
  remaining_amount: number;
  progress_percent: number;
  deadline: string | null;
  category: string;
  status: GoalStatus;
  created_at: string;
  updated_at: string;
}

export interface GoalCreatePayload {
  name: string;
  target_amount: number;
  deadline?: string | null;
  category?: string;
}

export type TransactionType =
  | "income"
  | "expense"
  | "goal_deposit"
  | "goal_withdraw";

export type BudgetGroup = "needs" | "wants" | "savings";

export interface Transaction {
  id: string;
  type: TransactionType;
  amount: number;
  category: string;
  account: string;
  budget_group: BudgetGroup | null;
  goal_id: string | null;
  note: string;
  occurred_at: string;
  created_at: string;
  updated_at: string;
}

export interface TransactionCreatePayload {
  type: TransactionType;
  amount: number;
  category: string;
  account?: string;
  budget_group?: BudgetGroup | null;
  goal_id?: string | null;
  note?: string;
  occurred_at?: string | null;
}

export interface TransactionQueryParams {
  type?: TransactionType;
  category?: string;
  goal_id?: string;
  limit?: number;
}