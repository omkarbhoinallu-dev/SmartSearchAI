import { useEffect, useState } from 'react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { AppLayout } from '@/layouts/AppLayout'
import { analyticsApi } from '@/services/api'
import type { AnalyticsDashboard } from '@/types'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'
import { formatRelativeDate } from '@/lib/utils'

const PIE_COLORS = ['#6366f1', '#f59e0b', '#10b981', '#ef4444', '#64748b']

export function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsDashboard | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const res = await analyticsApi.dashboard()
        setData(res)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  return (
    <AppLayout>
      <div className="space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Search & Skill Analytics</h1>
          <p className="text-sm text-muted-foreground">
            Insights across your semantic searches, matched skills, market demand, and applications.
          </p>
        </div>

        {loading || !data ? (
          <div className="grid gap-6 md:grid-cols-2">
            {[1, 2, 3, 4].map((i) => (
              <Skeleton key={i} className="h-72 w-full" />
            ))}
          </div>
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <Card className="p-4">
                <p className="text-xs text-muted-foreground">Indexed Demo Roles</p>
                <p className="mt-1 text-2xl font-bold">{data.total_jobs}</p>
              </Card>
              <Card className="p-4">
                <p className="text-xs text-muted-foreground">Total Searches</p>
                <p className="mt-1 text-2xl font-bold">{data.total_searches}</p>
              </Card>
              <Card className="p-4">
                <p className="text-xs text-muted-foreground">Saved Jobs</p>
                <p className="mt-1 text-2xl font-bold">{data.saved_jobs_count}</p>
              </Card>
              <Card className="p-4">
                <p className="text-xs text-muted-foreground">Applications</p>
                <p className="mt-1 text-2xl font-bold">{data.applications_count}</p>
              </Card>
            </div>

            <div className="grid gap-6 lg:grid-cols-2">
              {/* Market Skill Demand */}
              <Card className="p-5">
                <h2 className="mb-1 text-base font-semibold">Top In-Demand Skills Across Jobs</h2>
                <p className="mb-4 text-xs text-muted-foreground">
                  Most frequently required technical skills in the job dataset
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.market_skill_demand.slice(0, 8)} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis type="number" fontSize={12} />
                      <YAxis dataKey="skill" type="category" width={120} fontSize={11} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#6366f1" radius={[0, 6, 6, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              {/* Top Matched Skills */}
              <Card className="p-5">
                <h2 className="mb-1 text-base font-semibold">Your Most Frequently Matched Skills</h2>
                <p className="mb-4 text-xs text-muted-foreground">
                  Skills appearing across your semantic searches and profile
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={data.top_matched_skills}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis dataKey="skill" fontSize={11} />
                      <YAxis fontSize={12} allowDecimals={false} />
                      <Tooltip />
                      <Bar dataKey="count" fill="#10b981" radius={[6, 6, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              {/* Application Status Pie */}
              <Card className="p-5">
                <h2 className="mb-1 text-base font-semibold">Application Pipeline Breakdown</h2>
                <p className="mb-4 text-xs text-muted-foreground">
                  Distribution of your applications by current stage
                </p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={data.application_status_breakdown}
                        dataKey="count"
                        nameKey="status"
                        cx="50%"
                        cy="50%"
                        innerRadius={52}
                        outerRadius={86}
                        paddingAngle={3}
                      >
                        {data.application_status_breakdown.map((_, idx) => (
                          <Cell key={idx} fill={PIE_COLORS[idx % PIE_COLORS.length]} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>
                <div className="mt-2 flex flex-wrap justify-center gap-3 text-xs">
                  {data.application_status_breakdown.map((st, idx) => (
                    <span key={st.status} className="inline-flex items-center gap-1.5 capitalize">
                      <span
                        className="h-2.5 w-2.5 rounded-full"
                        style={{ backgroundColor: PIE_COLORS[idx % PIE_COLORS.length] }}
                      />
                      {st.status}: {st.count}
                    </span>
                  ))}
                </div>
              </Card>

              {/* Search Activity Trend */}
              <Card className="p-5">
                <h2 className="mb-1 text-base font-semibold">Search Activity Trend</h2>
                <p className="mb-4 text-xs text-muted-foreground">Daily semantic & hybrid search queries</p>
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <AreaChart data={data.search_activity_trend}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.2} />
                      <XAxis dataKey="date" fontSize={11} />
                      <YAxis fontSize={12} allowDecimals={false} />
                      <Tooltip />
                      <Area
                        type="monotone"
                        dataKey="searches"
                        stroke="#6366f1"
                        fill="#6366f1"
                        fillOpacity={0.2}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                </div>
              </Card>
            </div>

            {/* Search History Log */}
            <Card className="p-5">
              <h2 className="mb-4 text-base font-semibold">Recent Search Log</h2>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-border text-xs text-muted-foreground">
                      <th className="pb-2 font-medium">Query</th>
                      <th className="pb-2 font-medium">Mode</th>
                      <th className="pb-2 font-medium">Matched Skills</th>
                      <th className="pb-2 font-medium">Results</th>
                      <th className="pb-2 font-medium">When</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-border/60">
                    {data.recent_searches.map((row) => (
                      <tr key={row.id}>
                        <td className="py-2.5 pr-4 font-medium">{row.query}</td>
                        <td className="py-2.5 pr-4">
                          <Badge variant="secondary" className="capitalize">
                            {row.search_mode}
                          </Badge>
                        </td>
                        <td className="py-2.5 pr-4">
                          <div className="flex flex-wrap gap-1">
                            {row.matched_skills.slice(0, 4).map((sk) => (
                              <Badge key={sk} variant="outline">
                                {sk}
                              </Badge>
                            ))}
                          </div>
                        </td>
                        <td className="py-2.5 pr-4">{row.results_count}</td>
                        <td className="py-2.5 text-xs text-muted-foreground">
                          {formatRelativeDate(row.created_at)}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          </>
        )}
      </div>
    </AppLayout>
  )
}
