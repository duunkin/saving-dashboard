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

export interface BudgetItem {
  id: string;
  category: string;
  monthly_limit: number;
  budget_group: BudgetGroup;
  month: string;
  created_at: string;
  updated_at: string;
}

export interface BudgetCreatePayload {
  category: string;
  monthly_limit: number;
  budget_group?: BudgetGroup;
  month?: string;
}

export interface BudgetStatusItem {
  id: string;
  category: string;
  budget_group: BudgetGroup;
  monthly_limit: number;
  spent: number;
  remaining: number;
  usage_percent: number;
  is_exceeded: boolean;
}

export interface DashboardSummary {
  month: string;
  kpis: {
    total_income: number;
    total_expense: number;
    net_savings: number;
    savings_rate_percent: number;
    expense_ratio_percent: number;
    total_in_goals: number;
    goal_deposits: number;
    goal_withdrawals: number;
  };
  rule_50_30_20: {
    actual: Record<BudgetGroup, number>;
    actual_percent: Record<BudgetGroup, number>;
    target_percent: Record<BudgetGroup, number>;
    target_amount: Record<BudgetGroup, number>;
    over_target: {
      needs: boolean;
      wants: boolean;
      savings_shortfall: boolean;
    };
  };
  emergency_runway: {
    runway_months: number;
    recommended_months: number;
    liquid_cash: number;
    monthly_essential_expense: number;
    recommended_target: number;
    status: "healthy" | "moderate" | "low";
  };
  expense_treemap: Array<{ category: string; amount: number }>;
  budget_status: BudgetStatusItem[];
  monthly_trend: Array<{
    month: string;
    income: number;
    expense: number;
    net_savings: number;
    savings_rate: number;
  }>;
}

export interface CompoundSimulatePayload {
  principal: number;
  monthly_contribution: number;
  annual_rate_percent: number;
  years: number;
}

export interface CompoundSimulateResult {
  years: number;
  annual_rate_percent: number;
  monthly_contribution: number;
  total_contributed: number;
  estimated_interest: number;
  projected_balance: number;
  yearly_schedule: Array<{
    year: number;
    projected_balance: number;
    total_contributed: number;
    estimated_interest: number;
  }>;
}