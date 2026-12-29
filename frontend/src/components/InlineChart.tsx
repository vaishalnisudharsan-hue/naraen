import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ChartSpec } from "../types";

const PALETTE = ["#0E7490", "#0284C7", "#DC2626", "#D97706", "#059669", "#6366F1"];

export function InlineChart({ spec }: { spec: ChartSpec }) {
  return (
    <div className="rounded-xl border border-slate-200/90 bg-white p-4 shadow-sm">
      <div className="mb-3">
        <h4 className="text-xs font-bold text-slate-900">{spec.title}</h4>
        {spec.subtitle && <p className="text-[11px] text-slate-500">{spec.subtitle}</p>}
      </div>

      <div className="h-[230px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          {spec.type === "pie" ? (
            <PieChart>
              <Pie
                data={spec.data}
                dataKey={spec.series[0]?.key || "value"}
                nameKey={spec.x_key}
                cx="50%"
                cy="48%"
                innerRadius={48}
                outerRadius={78}
                paddingAngle={2}
              >
                {spec.data.map((entry, idx) => (
                  <Cell
                    key={`cell-${idx}`}
                    fill={(entry.color as string) || PALETTE[idx % PALETTE.length]}
                  />
                ))}
              </Pie>
              <Tooltip
                formatter={(val: number) => [`${val.toLocaleString()} ${spec.unit || ""}`.trim(), "Count"]}
                contentStyle={{ borderRadius: 10, borderColor: "#E2E8F0", fontSize: 12 }}
              />
              <Legend wrapperStyle={{ fontSize: 11 }} />
            </PieChart>
          ) : spec.type === "line" ? (
            <LineChart data={spec.data} margin={{ top: 8, right: 16, left: -6, bottom: 4 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
              <XAxis dataKey={spec.x_key} tick={{ fontSize: 11, fill: "#475569" }} />
              <YAxis tick={{ fontSize: 11, fill: "#475569" }} unit={spec.unit === "%" ? "%" : ""} />
              <Tooltip contentStyle={{ borderRadius: 10, borderColor: "#E2E8F0", fontSize: 12 }} />
              <Legend wrapperStyle={{ fontSize: 11 }} />
              {spec.series.map((s, idx) => (
                <Line
                  key={s.key}
                  type="monotone"
                  dataKey={s.key}
                  name={s.label}
                  stroke={s.color || PALETTE[idx % PALETTE.length]}
                  strokeWidth={2.5}
                  dot={{ r: 3.5 }}
                  activeDot={{ r: 5 }}
                />
              ))}
            </LineChart>
          ) : (
            <BarChart data={spec.data} margin={{ top: 8, right: 12, left: -6, bottom: 18 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" vertical={false} />
              <XAxis
                dataKey={spec.x_key}
                tick={{ fontSize: 10, fill: "#475569" }}
                interval={0}
                angle={spec.data.length > 5 ? -22 : 0}
                textAnchor={spec.data.length > 5 ? "end" : "middle"}
                height={spec.data.length > 5 ? 48 : 28}
              />
              <YAxis tick={{ fontSize: 11, fill: "#475569" }} />
              <Tooltip contentStyle={{ borderRadius: 10, borderColor: "#E2E8F0", fontSize: 12 }} />
              {spec.series.length > 1 && <Legend wrapperStyle={{ fontSize: 11 }} />}
              {spec.series.map((s, idx) => (
                <Bar
                  key={s.key}
                  dataKey={s.key}
                  name={s.label}
                  fill={s.color || PALETTE[idx % PALETTE.length]}
                  stackId={spec.type === "stacked_bar" ? s.stack_id || "stack" : undefined}
                  radius={spec.type === "stacked_bar" ? [0, 0, 0, 0] : [5, 5, 0, 0]}
                >
                  {spec.series.length === 1 &&
                    spec.data.map((entry, eIdx) => (
                      <Cell
                        key={`bar-${eIdx}`}
                        fill={(entry.color as string) || s.color || PALETTE[idx % PALETTE.length]}
                      />
                    ))}
                </Bar>
              ))}
            </BarChart>
          )}
        </ResponsiveContainer>
      </div>
    </div>
  );
}
