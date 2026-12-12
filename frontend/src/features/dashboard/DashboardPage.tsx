import { useCallback, useEffect, useMemo, useState } from "react";
import type { FormEvent } from "react";
import {
  ArrowDownRight,
  ArrowUpRight,
  Landmark,
  LogOut,
  PiggyBank,
  Plus,
  RefreshCw,
  Trash2,
  TrendingUp,
  Wallet,
} from "lucide-react";
import {
  Bar,
  CartesianGrid,
  Cell,
  ComposedChart,
  Legend,
  Line,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { useAuth } from "../auth/useAuth";
import { getApiErrorMessage } from "../../services/apiClient";
import { goalApi } from "../../services/goalApi";
import { transactionApi } from "../../services/transactionApi";
import type {
  BudgetGroup,
  SavingGoal,
  Transaction,
  TransactionType,
} from "../../types/finance";
import { formatDateVN, formatShortVND, formatVND } from "../../utils/format";

const BUDGET_COLORS: Record<BudgetGroup, string> = {
  needs: "#1d4ed8",
  wants: "#0ea5e9",
  savings: "#10b981",
};

const BUDGET_LABELS: Record<BudgetGroup, string> = {
  needs: "Thiết yếu (50%)",
  wants: "Linh hoạt (30%)",
  savings: "Tiết kiệm (20%)",
};

const TX_TYPE_LABELS: Record<TransactionType, string> = {
  income: "Thu nhập",
  expense: "Chi tiêu",
  goal_deposit: "Nạp hũ",
  goal_withdraw: "Rút hũ",
};

export function DashboardPage() {
  const { profile, logout } = useAuth();

  const [goals, setGoals] = useState<SavingGoal[]>([]);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedAccount, setSelectedAccount] = useState<string>("ALL");

  // Modal state
  const [showGoalModal, setShowGoalModal] = useState(false);
  const [showTxModal, setShowTxModal] = useState(false);
  const [saving, setSaving] = useState(false);

  // Form tạo Hũ tiết kiệm
  const [goalName, setGoalName] = useState("");
  const [goalTarget, setGoalTarget] = useState("");
  const [goalDeadline, setGoalDeadline] = useState("");
  const [goalCategory, setGoalCategory] = useState("emergency");

  // Form tạo Giao dịch
  const [txType, setTxType] = useState<TransactionType>("expense");
  const [txAmount, setTxAmount] = useState("");
  const [txCategory, setTxCategory] = useState("Ăn uống");
  const [txAccount, setTxAccount] = useState("Vietcombank");
  const [txBudgetGroup, setTxBudgetGroup] = useState<BudgetGroup>("needs");
  const [txGoalId, setTxGoalId] = useState("");
  const [txNote, setTxNote] = useState("");

  const fetchAll = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [goalList, txList] = await Promise.all([
        goalApi.list(),
        transactionApi.list({ limit: 300 }),
      ]);
      setGoals(goalList);
      setTransactions(txList);
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;

    async function loadInitial() {
      try {
        const [goalList, txList] = await Promise.all([
            goalApi.list(),
            transactionApi.list({ limit: 300 }),
        ]);
        if (!active) return;
        setGoals(goalList);
        setTransactions(txList);
      } catch (err) {
        if (!active) return;
        setError(getApiErrorMessage(err));
      } finally {
        if (active) setLoading(false);
      }
    }

    void loadInitial();

    return () => {
      active = false;
    };
  },[]);

  // Danh sách tài khoản duy nhất cho bộ lọc
  const accounts = useMemo(() => {
    const set = new Set(transactions.map((t) => t.account));
    return ["ALL", ...Array.from(set)];
  }, [transactions]);

  const filteredTx = useMemo(() => {
    if (selectedAccount === "ALL") return transactions;
    return transactions.filter((t) => t.account === selectedAccount);
  }, [transactions, selectedAccount]);

  // Tính KPI tổng quan Mẫu 2
  const metrics = useMemo(() => {
    let income = 0;
    let expense = 0;
    let netGoalSaved = 0;

    for (const tx of filteredTx) {
      if (tx.type === "income") income += tx.amount;
      else if (tx.type === "expense") expense += tx.amount;
      else if (tx.type === "goal_deposit") netGoalSaved += tx.amount;
      else if (tx.type === "goal_withdraw") netGoalSaved -= tx.amount;
    }

    const netSavings = income - expense;
    const expenseRatio = income > 0 ? Math.round((expense / income) * 1000) / 10 : 0;
    const totalInGoals = goals.reduce((acc, g) => acc + g.current_amount, 0);

    return { income, expense, netSavings, expenseRatio, totalInGoals, netGoalSaved };
  }, [filteredTx, goals]);

  // Dữ liệu Donut 50/30/20
  const rule503020Data = useMemo(() => {
    const totals: Record<BudgetGroup, number> = {
      needs: 0,
      wants: 0,
      savings: 0,
    };

    for (const tx of filteredTx) {
      if (tx.type === "expense") {
        const group = tx.budget_group ?? "needs";
        totals[group] += tx.amount;
      } else if (tx.type === "goal_deposit") {
        totals.savings += tx.amount;
      }
    }

    return (Object.keys(totals) as BudgetGroup[])
      .map((key) => ({
        key,
        name: BUDGET_LABELS[key],
        value: totals[key],
        color: BUDGET_COLORS[key],
      }))
      .filter((item) => item.value > 0);
  }, [filteredTx]);

  // Dữ liệu biểu đồ Cột + Đường xu hướng theo tháng
  const monthlyTrendData = useMemo(() => {
    const bucket = new Map<string, { income: number; expense: number }>();

    for (const tx of filteredTx) {
      const monthKey = tx.occurred_at.slice(0, 7); // YYYY-MM
      const current = bucket.get(monthKey) ?? { income: 0, expense: 0 };
      if (tx.type === "income") current.income += tx.amount;
      if (tx.type === "expense") current.expense += tx.amount;
      bucket.set(monthKey, current);
    }

    return Array.from(bucket.entries())
      .sort(([a], [b]) => a.localeCompare(b))
      .slice(-6)
      .map(([month, val]) => {
        const net = val.income - val.expense;
        const rate =
          val.income > 0 ? Math.round((net / val.income) * 1000) / 10 : 0;
        return {
          month,
          netSavings: net,
          savingsRate: rate,
        };
      });
  }, [filteredTx]);

  // Xử lý tạo Hũ tiết kiệm
  const handleCreateGoal = async (e: FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    try {
      await goalApi.create({
        name: goalName,
        target_amount: Number(goalTarget),
        deadline: goalDeadline || null,
        category: goalCategory,
      });
      setGoalName("");
      setGoalTarget("");
      setGoalDeadline("");
      setShowGoalModal(false);
      await fetchAll();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  // Xử lý tạo Giao dịch (tự đồng bộ số dư Hũ trên Backend)
  const handleCreateTransaction = async (e: FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setError(null);
    const isGoalTx = txType === "goal_deposit" || txType === "goal_withdraw";
    try {
      await transactionApi.create({
        type: txType,
        amount: Number(txAmount),
        category: txCategory,
        account: txAccount,
        budget_group:
          txType === "expense"
            ? txBudgetGroup
            : txType === "goal_deposit"
              ? "savings"
              : null,
        goal_id: isGoalTx ? txGoalId : null,
        note: txNote,
      });
      setTxAmount("");
      setTxNote("");
      setShowTxModal(false);
      await fetchAll();
    } catch (err) {
      setError(getApiErrorMessage(err));
    } finally {
      setSaving(false);
    }
  };

  const handleDeleteGoal = async (goalId: string) => {
    try {
      await goalApi.remove(goalId);
      await fetchAll();
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  const handleDeleteTransaction = async (txId: string) => {
    try {
      await transactionApi.remove(txId);
      await fetchAll();
    } catch (err) {
      setError(getApiErrorMessage(err));
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      {/* Thanh điều hướng trên cùng - Tông xanh dương ngân hàng (Mẫu 2) */}
      <header className="sticky top-0 z-20 border-b border-slate-200 bg-white/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-blue-700 text-white shadow-sm">
              <Landmark className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold text-slate-900 sm:text-lg">
                Kiểm Soát Dòng Tiền
              </h1>
              <p className="text-xs text-slate-500">
                {profile?.email ?? "Tài khoản cá nhân"}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <select
              value={selectedAccount}
              onChange={(e) => setSelectedAccount(e.target.value)}
              className="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700 focus:border-blue-600 focus:outline-none sm:text-sm"
            >
              {accounts.map((acc) => (
                <option key={acc} value={acc}>
                  {acc === "ALL" ? "Tất cả tài khoản" : acc}
                </option>
              ))}
            </select>

            <button
              type="button"
              onClick={() => void fetchAll()}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-slate-100"
              title="Làm mới dữ liệu"
            >
              <RefreshCw className={`h-4 w-4 ${loading ? "animate-spin" : ""}`} />
            </button>

            <button
              type="button"
              onClick={() => setShowTxModal(true)}
              className="flex items-center gap-1.5 rounded-lg bg-blue-700 px-3 py-2 text-xs font-semibold text-white hover:bg-blue-800 sm:text-sm"
            >
              <Plus className="h-4 w-4" />
              <span>Giao dịch</span>
            </button>

            <button
              type="button"
              onClick={() => void logout()}
              className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-red-50 hover:text-red-600"
              title="Đăng xuất"
            >
              <LogOut className="h-4 w-4" />
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-6 px-4 py-6 sm:px-6">
        {error && (
          <div className="rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Hàng 1: 4 Thẻ KPI chuẩn Mẫu 2 */}
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            title="Tổng Thu Nhập"
            value={formatVND(metrics.income)}
            subtitle="Dòng tiền vào đã ghi nhận"
            icon={<ArrowUpRight className="h-5 w-5 text-emerald-600" />}
            accent="bg-emerald-50"
          />
          <KpiCard
            title="Tổng Chi Tiêu"
            value={formatVND(metrics.expense)}
            subtitle={`Tỷ lệ Chi/Thu: ${metrics.expenseRatio}%`}
            icon={<ArrowDownRight className="h-5 w-5 text-rose-600" />}
            accent="bg-rose-50"
          />
          <KpiCard
            title="Tiết Kiệm Ròng"
            value={formatVND(metrics.netSavings)}
            subtitle="Thu nhập trừ Chi tiêu"
            icon={<TrendingUp className="h-5 w-5 text-blue-700" />}
            accent="bg-blue-50"
          />
          <KpiCard
            title="Tổng Tiền Trong Hũ"
            value={formatVND(metrics.totalInGoals)}
            subtitle={`${goals.length} hũ mục tiêu đang theo dõi`}
            icon={<PiggyBank className="h-5 w-5 text-indigo-700" />}
            accent="bg-indigo-50"
          />
        </section>

        {/* Hàng 2: Biểu đồ Xu hướng (Cột + Đường) & Donut Quy tắc 50/30/20 */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
            <div className="mb-4">
              <h2 className="text-base font-bold text-slate-900">
                Xu Hướng Tiết Kiệm Theo Tháng
              </h2>
              <p className="text-xs text-slate-500">
                Cột: Tiết kiệm ròng (VNĐ) • Đường: Tỷ lệ tiết kiệm (%)
              </p>
            </div>
            {monthlyTrendData.length === 0 ? (
              <EmptyChartState text="Thêm giao dịch Thu/Chi để hiển thị biểu đồ xu hướng theo tháng." />
            ) : (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <ComposedChart data={monthlyTrendData}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                    <XAxis dataKey="month" tick={{ fontSize: 12 }} />
                    <YAxis
                      yAxisId="left"
                      tickFormatter={formatShortVND}
                      tick={{ fontSize: 12 }}
                    />
                    <YAxis
                      yAxisId="right"
                      orientation="right"
                      unit="%"
                      tick={{ fontSize: 12 }}
                    />
                    <Tooltip
                      formatter={(value, name) =>
                        name === "Tỷ lệ tiết kiệm (%)"
                          ? `${Number(value ?? 0)}%`
                          : formatVND(Number(value ?? 0))
                      }
                    />
                    <Legend />
                    <Bar
                      yAxisId="left"
                      dataKey="netSavings"
                      name="Tiết kiệm ròng"
                      fill="#1d4ed8"
                      radius={[6, 6, 0, 0]}
                    />
                    <Line
                      yAxisId="right"
                      type="monotone"
                      dataKey="savingsRate"
                      name="Tỷ lệ tiết kiệm (%)"
                      stroke="#10b981"
                      strokeWidth={2.5}
                      dot={{ r: 4 }}
                    />
                  </ComposedChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="mb-4">
              <h2 className="text-base font-bold text-slate-900">
                Phân Bổ Quy Tắc 50/30/20
              </h2>
              <p className="text-xs text-slate-500">
                Thiết yếu • Linh hoạt • Tiết kiệm
              </p>
            </div>
            {rule503020Data.length === 0 ? (
              <EmptyChartState text="Chưa có dữ liệu chi tiêu hoặc nạp hũ." />
            ) : (
              <div className="h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={rule503020Data}
                      dataKey="value"
                      nameKey="name"
                      innerRadius={58}
                      outerRadius={88}
                      paddingAngle={4}
                    >
                      {rule503020Data.map((entry) => (
                        <Cell key={entry.key} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(value) => formatVND(Number(value ?? 0))}
                    />
                    <Legend />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            )}
          </div>
        </section>

        {/* Hàng 3: Hũ Tiết Kiệm & Lịch Sử Giao Dịch */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-3">
          {/* Cột Hũ Tiết Kiệm */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-900">
                  Hũ Tiết Kiệm
                </h2>
                <p className="text-xs text-slate-500">
                  Đồng bộ tự động khi nạp/rút
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowGoalModal(true)}
                className="flex items-center gap-1 rounded-lg bg-blue-50 px-3 py-1.5 text-xs font-semibold text-blue-700 hover:bg-blue-100"
              >
                <Plus className="h-3.5 w-3.5" />
                Tạo hũ
              </button>
            </div>

            {goals.length === 0 ? (
              <p className="py-8 text-center text-sm text-slate-500">
                Chưa có hũ tiết kiệm nào. Hãy tạo hũ đầu tiên của bạn.
              </p>
            ) : (
              <div className="space-y-4">
                {goals.map((goal) => (
                  <div
                    key={goal.id}
                    className="rounded-xl border border-slate-100 bg-slate-50/80 p-3.5"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className="text-sm font-semibold text-slate-900">
                          {goal.name}
                        </p>
                        <p className="text-xs text-slate-500">
                          {formatVND(goal.current_amount)} /{" "}
                          {formatVND(goal.target_amount)}
                        </p>
                      </div>
                      <button
                        type="button"
                        onClick={() => void handleDeleteGoal(goal.id)}
                        className="text-slate-400 hover:text-rose-600"
                        title="Xóa hũ"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    </div>
                    <div className="mt-2.5 h-2 w-full overflow-hidden rounded-full bg-slate-200">
                      <div
                        className={`h-full rounded-full transition-all ${
                          goal.status === "completed"
                            ? "bg-emerald-500"
                            : "bg-blue-600"
                        }`}
                        style={{ width: `${goal.progress_percent}%` }}
                      />
                    </div>
                    <div className="mt-1.5 flex items-center justify-between text-xs">
                      <span className="font-semibold text-blue-700">
                        {goal.progress_percent}%
                      </span>
                      <span className="text-slate-500">
                        {goal.deadline ? `Hạn: ${goal.deadline}` : goal.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Cột Nhật Ký Giao Dịch */}
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs lg:col-span-2">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="text-base font-bold text-slate-900">
                  Nhật Ký Giao Dịch Gần Đây
                </h2>
                <p className="text-xs text-slate-500">
                  Hiển thị {filteredTx.length} giao dịch từ Firestore qua FastAPI
                </p>
              </div>
              <Wallet className="h-5 w-5 text-slate-400" />
            </div>

            {filteredTx.length === 0 ? (
              <p className="py-12 text-center text-sm text-slate-500">
                Chưa có giao dịch nào. Bấm nút <strong>+ Giao dịch</strong> ở góc
                trên để ghi nhận khoản đầu tiên.
              </p>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs uppercase text-slate-500">
                      <th className="py-2.5 pr-3">Ngày</th>
                      <th className="py-2.5 pr-3">Loại</th>
                      <th className="py-2.5 pr-3">Danh mục</th>
                      <th className="py-2.5 pr-3">Tài khoản</th>
                      <th className="py-2.5 pr-3 text-right">Số tiền</th>
                      <th className="py-2.5 text-right">Xóa</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {filteredTx.slice(0, 15).map((tx) => {
                      const isPositive =
                        tx.type === "income" || tx.type === "goal_deposit";
                      return (
                        <tr key={tx.id} className="hover:bg-slate-50">
                          <td className="whitespace-nowrap py-3 pr-3 text-xs text-slate-500">
                            {formatDateVN(tx.occurred_at)}
                          </td>
                          <td className="whitespace-nowrap py-3 pr-3">
                            <span
                              className={`inline-flex rounded-full px-2 py-0.5 text-xs font-medium ${
                                tx.type === "income"
                                  ? "bg-emerald-50 text-emerald-700"
                                  : tx.type === "expense"
                                    ? "bg-rose-50 text-rose-700"
                                    : "bg-blue-50 text-blue-700"
                              }`}
                            >
                              {TX_TYPE_LABELS[tx.type]}
                            </span>
                          </td>
                          <td className="py-3 pr-3 font-medium text-slate-800">
                            {tx.category}
                            {tx.note && (
                              <p className="text-xs font-normal text-slate-400">
                                {tx.note}
                              </p>
                            )}
                          </td>
                          <td className="whitespace-nowrap py-3 pr-3 text-xs text-slate-600">
                            {tx.account}
                          </td>
                          <td
                            className={`whitespace-nowrap py-3 pr-3 text-right font-semibold ${
                              isPositive ? "text-emerald-600" : "text-rose-600"
                            }`}
                          >
                            {isPositive ? "+" : "-"}
                            {formatVND(tx.amount)}
                          </td>
                          <td className="py-3 text-right">
                            <button
                              type="button"
                              onClick={() => void handleDeleteTransaction(tx.id)}
                              className="text-slate-400 hover:text-rose-600"
                              title="Xóa giao dịch"
                            >
                              <Trash2 className="h-4 w-4" />
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>
      </main>

      {/* Modal Tạo Hũ Tiết Kiệm */}
      {showGoalModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
            <h3 className="mb-4 text-lg font-bold text-slate-900">
              Tạo Hũ Tiết Kiệm Mới
            </h3>
            <form onSubmit={handleCreateGoal} className="space-y-3.5">
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700">
                  Tên hũ
                </label>
                <input
                  required
                  value={goalName}
                  onChange={(e) => setGoalName(e.target.value)}
                  placeholder="Ví dụ: Quỹ dự phòng 6 tháng"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700">
                  Mục tiêu (VNĐ)
                </label>
                <input
                  type="number"
                  required
                  min={1000}
                  value={goalTarget}
                  onChange={(e) => setGoalTarget(e.target.value)}
                  placeholder="50000000"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Hạn chót
                  </label>
                  <input
                    type="date"
                    value={goalDeadline}
                    onChange={(e) => setGoalDeadline(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Phân loại
                  </label>
                  <input
                    value={goalCategory}
                    onChange={(e) => setGoalCategory(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowGoalModal(false)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700"
                >
                  Hủy
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
                >
                  {saving ? "Đang lưu..." : "Lưu hũ"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal Tạo Giao Dịch */}
      {showTxModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4">
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl">
            <h3 className="mb-4 text-lg font-bold text-slate-900">
              Ghi Nhận Giao Dịch Mới
            </h3>
            <form onSubmit={handleCreateTransaction} className="space-y-3.5">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Loại giao dịch
                  </label>
                  <select
                    value={txType}
                    onChange={(e) =>
                      setTxType(e.target.value as TransactionType)
                    }
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  >
                    <option value="expense">Chi tiêu</option>
                    <option value="income">Thu nhập</option>
                    <option value="goal_deposit">Nạp vào hũ</option>
                    <option value="goal_withdraw">Rút từ hũ</option>
                  </select>
                </div>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Số tiền (VNĐ)
                  </label>
                  <input
                    type="number"
                    required
                    min={1}
                    value={txAmount}
                    onChange={(e) => setTxAmount(e.target.value)}
                    placeholder="500000"
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              </div>

              {(txType === "goal_deposit" || txType === "goal_withdraw") && (
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Chọn hũ tiết kiệm
                  </label>
                  <select
                    required
                    value={txGoalId}
                    onChange={(e) => setTxGoalId(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  >
                    <option value="">-- Chọn hũ --</option>
                    {goals.map((g) => (
                      <option key={g.id} value={g.id}>
                        {g.name} (Hiện có: {formatVND(g.current_amount)})
                      </option>
                    ))}
                  </select>
                </div>
              )}

              {txType === "expense" && (
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Nhóm 50/30/20
                  </label>
                  <select
                    value={txBudgetGroup}
                    onChange={(e) =>
                      setTxBudgetGroup(e.target.value as BudgetGroup)
                    }
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  >
                    <option value="needs">Thiết yếu (Needs - 50%)</option>
                    <option value="wants">Linh hoạt (Wants - 30%)</option>
                    <option value="savings">Tiết kiệm (Savings - 20%)</option>
                  </select>
                </div>
              )}

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Danh mục
                  </label>
                  <input
                    required
                    value={txCategory}
                    onChange={(e) => setTxCategory(e.target.value)}
                    placeholder="Ăn uống, Lương..."
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
                <div>
                  <label className="mb-1 block text-xs font-semibold text-slate-700">
                    Tài khoản / Ví
                  </label>
                  <input
                    required
                    value={txAccount}
                    onChange={(e) => setTxAccount(e.target.value)}
                    placeholder="Vietcombank, Tiền mặt..."
                    className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </div>
              </div>

              <div>
                <label className="mb-1 block text-xs font-semibold text-slate-700">
                  Ghi chú
                </label>
                <input
                  value={txNote}
                  onChange={(e) => setTxNote(e.target.value)}
                  placeholder="Tùy chọn"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                />
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => setShowTxModal(false)}
                  className="rounded-lg border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700"
                >
                  Hủy
                </button>
                <button
                  type="submit"
                  disabled={saving}
                  className="rounded-lg bg-blue-700 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-60"
                >
                  {saving ? "Đang lưu..." : "Lưu giao dịch"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

function KpiCard({
  title,
  value,
  subtitle,
  icon,
  accent,
}: {
  title: string;
  value: string;
  subtitle: string;
  icon: React.ReactNode;
  accent: string;
}) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
      <div className="flex items-center justify-between">
        <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
          {title}
        </p>
        <div className={`rounded-xl p-2 ${accent}`}>{icon}</div>
      </div>
      <p className="mt-3 text-2xl font-bold text-slate-900">{value}</p>
      <p className="mt-1 text-xs text-slate-500">{subtitle}</p>
    </div>
  );
}

function EmptyChartState({ text }: { text: string }) {
  return (
    <div className="flex h-72 items-center justify-center rounded-xl border border-dashed border-slate-200 bg-slate-50 px-6 text-center text-sm text-slate-500">
      {text}
    </div>
  );
}