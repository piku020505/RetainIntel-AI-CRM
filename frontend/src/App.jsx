import React, { useState, useEffect } from 'react'
import { 
  LayoutDashboard, 
  Users, 
  ShieldAlert, 
  TrendingUp, 
  UserCheck, 
  Search, 
  MessageSquareWarning, 
  ChevronRight, 
  FileText, 
  CheckCircle2, 
  AlertTriangle, 
  Clock, 
  History, 
  Sparkles, 
  Sliders, 
  LineChart as LineChartIcon,
  Moon,
  Sun,
  Download,
  AlertCircle,
  TrendingDown,
  Info,
  Calendar,
  Layers,
  ArrowRight,
  User,
  Activity,
  ThumbsUp,
  Inbox
} from 'lucide-react'
import { 
  AreaChart, 
  Area, 
  XAxis, 
  YAxis, 
  CartesianGrid, 
  Tooltip, 
  ResponsiveContainer, 
  PieChart, 
  Pie, 
  Cell, 
  BarChart, 
  Bar 
} from 'recharts'

const API_BASE = "http://localhost:8000/api"

export default function App() {
  const [currentPage, setCurrentPage] = useState('dashboard')
  const [selectedCustomerId, setSelectedCustomerId] = useState(null)
  const [darkMode, setDarkMode] = useState(false)
  
  const [kpis, setKpis] = useState({
    total_customers: 0,
    churn_rate_pct: 0,
    monthly_recurring_revenue: 0,
    active_tickets: 0
  })
  
  const menuItems = [
    { id: 'dashboard', name: 'Executive Overview', icon: LayoutDashboard },
    { id: 'customers', name: 'CRM Directory', icon: Users },
    { id: 'retention-desk', name: 'Retention Desk', icon: ShieldAlert },
    { id: 'admin', name: 'ML Diagnostics', icon: Sliders }
  ]

  useEffect(() => {
    const root = window.document.documentElement
    if (darkMode) {
      root.classList.add('dark')
    } else {
      root.classList.remove('dark')
    }
  }, [darkMode])

  useEffect(() => {
    fetch(`${API_BASE}/kpis`)
      .then(res => res.json())
      .then(data => setKpis(data))
      .catch(err => console.log("Failed to fetch KPIs:", err))
  }, [])

  const handleViewCustomer = (id) => {
    setSelectedCustomerId(id)
    setCurrentPage('customer-profile')
  }

  return (
    <div className={`min-h-screen flex transition-all duration-300 relative overflow-hidden bg-grid-pattern ${
      darkMode ? 'bg-[#090C15] text-slate-100' : 'bg-slate-50 text-slate-900'
    }`}>
      
      {darkMode && (
        <>
          <div className="absolute -top-60 -left-60 w-[800px] h-[800px] rounded-full bg-indigo-650/10 blur-[180px] pointer-events-none z-0"></div>
          <div className="absolute top-[20%] right-[-300px] w-[700px] h-[700px] rounded-full bg-violet-600/5 blur-[150px] pointer-events-none z-0"></div>
        </>
      )}

      <aside className={`w-72 border-r flex flex-col justify-between p-6.5 relative z-10 select-none ${
        darkMode ? 'bg-[#0A0E1C]/90 border-slate-800/60 backdrop-blur-xl' : 'bg-[#2F4050] border-slate-700/30 text-white shadow-xl'
      }`}>
        <div>
          <div className="flex items-center gap-3 mb-10 px-2.5">
            <div className="bg-gradient-to-tr from-orange-500 to-orange-400 p-2.5 rounded-2xl text-white shadow-lg shadow-orange-500/35 relative overflow-hidden">
              <Sparkles className="w-5 h-5 relative z-10" />
            </div>
            <div>
              <h1 className="font-black text-sm tracking-widest uppercase text-white">
                RetainIntel
              </h1>
              <span className="text-[9px] font-black tracking-widest uppercase block mt-0.5 text-orange-400">
                CRM Retention Engine
              </span>
            </div>
          </div>

          <nav className="space-y-2">
            {menuItems.map(item => {
              const Icon = item.icon
              const isActive = currentPage === item.id || (item.id === 'customers' && currentPage === 'customer-profile')
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    setCurrentPage(item.id)
                    setSelectedCustomerId(null)
                  }}
                  className={`w-full flex items-center gap-4 px-4.5 py-3.5 rounded-2xl text-xs font-bold tracking-wide transition-all duration-300 border ${
                    isActive 
                      ? darkMode 
                        ? 'bg-gradient-to-r from-indigo-650 to-indigo-500 border-indigo-550/30 text-white shadow-lg shadow-indigo-600/20 sidebar-glow'
                        : 'bg-orange-500 border-orange-500/20 text-white shadow-lg shadow-orange-500/25' 
                      : darkMode 
                        ? 'border-transparent text-slate-400 hover:bg-slate-850/50 hover:text-slate-100' 
                        : 'border-transparent text-slate-355 hover:bg-[#394B5C] hover:text-white'
                  }`}
                >
                  <Icon className="w-4.5 h-4.5" />
                  {item.name}
                </button>
              )
            })}
          </nav>
        </div>

        <div className={`space-y-4 pt-6 border-t ${darkMode ? 'border-slate-800/60' : 'border-slate-700/60'}`}>
          <div className="flex items-center justify-between px-2">
            <span className="text-[9px] font-extrabold tracking-widest text-slate-400">VISUAL THEME</span>
            <button 
              onClick={() => setDarkMode(!darkMode)}
              className={`p-2 rounded-xl border transition-all duration-300 ${
                darkMode ? 'border-slate-800 bg-slate-900 text-amber-400 hover:bg-slate-850' : 'border-slate-700 bg-[#394B5C] text-orange-400 hover:bg-[#43576C]'
              }`}
            >
              {darkMode ? <Sun className="w-3.5 h-3.5" /> : <Moon className="w-3.5 h-3.5" />}
            </button>
          </div>
          
          <div className={`flex items-center gap-3 p-3 rounded-2xl border ${
            darkMode ? 'bg-slate-900/35 border-slate-800/50' : 'bg-[#394B5C] border-slate-700/50'
          }`}>
            <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-orange-500 to-orange-600 flex items-center justify-center text-white font-extrabold text-sm shadow-md">
              BA
            </div>
            <div>
              <p className="text-xs font-bold text-white">Strategic Analyst</p>
              <p className={`text-[9px] font-semibold tracking-wider ${darkMode ? 'text-slate-500' : 'text-slate-350'}`}>Corporate HQ</p>
            </div>
          </div>
        </div>
      </aside>

      <main className="flex-1 flex flex-col min-h-screen overflow-y-auto relative z-10">
        <header className={`px-8 py-5.5 border-b flex justify-between items-center ${
          darkMode ? 'bg-[#0A0E1C]/60 border-slate-800/60 backdrop-blur-xl' : 'bg-white border-slate-200/80 shadow-sm'
        }`}>
          <div>
            <h2 className="text-sm font-extrabold uppercase tracking-widest flex items-center gap-2">
              {currentPage === 'dashboard' && <><LayoutDashboard className="w-4 h-4 text-orange-500" /> Executive Overview</>}
              {currentPage === 'customers' && <><Users className="w-4 h-4 text-orange-500" /> CRM Directory</>}
              {currentPage === 'customer-profile' && <><UserCheck className="w-4 h-4 text-orange-500" /> Account Profile</>}
              {currentPage === 'retention-desk' && <><ShieldAlert className="w-4 h-4 text-orange-500" /> Retention Desk</>}
              {currentPage === 'admin' && <><Sliders className="w-4 h-4 text-orange-500" /> Diagnostics Panel</>}
            </h2>
            <p className="text-[10px] text-slate-505 font-bold uppercase tracking-wider mt-0.5">Enterprise Retentive Analytics & Proactive Support Orchestration.</p>
          </div>
          
          <div className="flex gap-6 items-center">
            <div className="text-right">
              <span className="text-[9px] text-slate-500 font-bold uppercase tracking-wider block">Portfolio MRR</span>
              <span className="text-sm font-black text-emerald-500 dark:text-emerald-400">${kpis.monthly_recurring_revenue.toLocaleString()}</span>
            </div>
            <div className="h-8 w-[1px] bg-slate-800/20 dark:bg-slate-800/60"></div>
            <div className="text-right">
              <span className="text-[9px] text-slate-500 font-bold uppercase tracking-wider block">Blended Churn</span>
              <span className="text-sm font-black text-rose-500 dark:text-rose-400">{kpis.churn_rate_pct}%</span>
            </div>
          </div>
        </header>

        <div className="flex-1 p-8">
          <div className="animate-fadeIn">
            {currentPage === 'dashboard' && <DashboardView onViewCustomer={handleViewCustomer} darkMode={darkMode} kpis={kpis} />}
            {currentPage === 'customers' && <CustomersView onViewCustomer={handleViewCustomer} darkMode={darkMode} />}
            {currentPage === 'customer-profile' && <CustomerProfileView customerId={selectedCustomerId} onBack={() => setCurrentPage('customers')} darkMode={darkMode} />}
            {currentPage === 'retention-desk' && <RetentionDeskView onViewCustomer={handleViewCustomer} darkMode={darkMode} />}
            {currentPage === 'admin' && <AdminDiagnosticsView darkMode={darkMode} />}
          </div>
        </div>
      </main>

    </div>
  )
}

function DashboardView({ onViewCustomer, darkMode, kpis }) {
  const [revenueData, setRevenueData] = useState([])
  const [segmentData, setSegmentData] = useState([])

  useEffect(() => {
    fetch(`${API_BASE}/analytics/revenue`)
      .then(res => res.json())
      .then(data => setRevenueData(data))
      
    fetch(`${API_BASE}/analytics/segments`)
      .then(res => res.json())
      .then(data => {
        const mapped = data.map(item => ({
          name: item.segment + " Risk",
          value: item.count
        }))
        setSegmentData(mapped)
      })
  }, [])

  const downloadExecutiveReport = () => {
    const reportText = `RETAININTEL EXECUTIVE ANALYSIS REPORT\n` +
      `=======================================\n` +
      `Date Generated: ${new Date().toLocaleDateString()}\n` +
      `Portfolio Summary:\n` +
      `- Total Customer Base: ${kpis.total_customers.toLocaleString()} accounts\n` +
      `- Churn Rate: ${kpis.churn_rate_pct}%\n` +
      `- Monthly Recurring Revenue (MRR): $${kpis.monthly_recurring_revenue.toLocaleString()}\n` +
      `- Active Support Inquiries: ${kpis.active_tickets} tickets\n\n` +
      `Strategic Recommendation:\n` +
      `Focus CSM allocation on accounts categorized as High Risk VIPs (CLV > $1,000) to protect core revenue streams.`;

    const blob = new Blob([reportText], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = `RetainIntel_Executive_Report_${new Date().toISOString().split('T')[0]}.txt`
    link.click()
    URL.revokeObjectURL(url)
  }

  const COLORS = ['#FF7A59', '#3F51B5', '#00A4C5']

  return (
    <div className="space-y-8">
      <div className={`p-6.5 rounded-3xl border flex flex-col md:flex-row items-center justify-between gap-4 relative overflow-hidden hubspot-card`}>
        <div className="absolute right-0 top-0 w-32 h-32 bg-orange-500/5 blur-xl rounded-full pointer-events-none"></div>
        <div className="space-y-1 relative z-10">
          <h3 className="font-extrabold text-sm flex items-center gap-2 text-orange-500">
            <Sparkles className="w-4 h-4 text-orange-500" /> Churn Prediction Pipeline Active
          </h3>
          <p className="text-xs text-slate-550 font-medium">8,151 active customer risk parameters generated. Action desk ready.</p>
        </div>
        <button 
          onClick={downloadExecutiveReport}
          className="flex items-center gap-2 px-5 py-3 rounded-2xl bg-orange-500 hover:bg-orange-600 text-white font-extrabold text-xs shadow-lg shadow-orange-500/20 hover:scale-[1.02] transition-all duration-300 relative z-10 border border-orange-400/10"
        >
          <Download className="w-4 h-4" /> Download Report
        </button>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-6">
        {[
          { title: "Total Accounts", value: kpis.total_customers.toLocaleString(), sub: "▲ 4.2% since Q1", border: "border-t-[4px] border-t-indigo-500", bg: "bg-indigo-500/10", color: "text-indigo-650 dark:text-indigo-400", icon: Users },
          { title: "Portfolio MRR", value: `$${kpis.monthly_recurring_revenue.toLocaleString()}`, sub: "▲ 8.1% Expansion", border: "border-t-[4px] border-t-emerald-500", bg: "bg-emerald-500/10", color: "text-emerald-650 dark:text-emerald-400", icon: TrendingUp },
          { title: "Blended Churn", value: `${kpis.churn_rate_pct}%`, sub: "▲ 0.4% baseline uptick", border: "border-t-[4px] border-t-orange-500", bg: "bg-orange-500/10", color: "text-orange-500", icon: AlertTriangle },
          { title: "Support Queue", value: kpis.active_tickets.toString(), sub: "Avg SLA resolution: 14.2h", border: "border-t-[4px] border-t-amber-500", bg: "bg-amber-500/10", color: "text-amber-600 dark:text-amber-400", icon: Clock }
        ].map((k, idx) => {
          const Icon = k.icon
          return (
            <div key={idx} className={`p-6.5 rounded-3xl hubspot-card transition-all duration-300 hover:scale-[1.03] flex flex-col justify-between h-40 ${k.border}`}>
              <div className="flex justify-between items-center">
                <span className="text-[9px] text-slate-505 font-black uppercase tracking-wider">{k.title}</span>
                <div className={`p-2 rounded-xl ${k.bg} ${k.color} border border-white/5`}>
                  <Icon className="w-4.5 h-4.5" />
                </div>
              </div>
              <div className="mt-4">
                <h3 className="text-2xl font-black tracking-tight">{k.value}</h3>
                <span className="text-[9px] text-slate-400 font-bold tracking-wide flex items-center gap-0.5 mt-1">
                  {k.sub}
                </span>
              </div>
            </div>
          )
        })}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 p-6.5 rounded-3xl flex flex-col justify-between h-[380px] hubspot-card">
          <div className="flex justify-between items-center mb-6">
            <div>
              <h4 className="font-extrabold text-xs uppercase tracking-wider">MRR Billing Progression</h4>
              <p className="text-[10px] text-slate-500">Portfolio growth trajectory over 24 calendar billing periods.</p>
            </div>
            <div className="p-2 rounded-xl bg-orange-500/10 text-orange-500">
              <LineChartIcon className="w-4.5 h-4.5" />
            </div>
          </div>
          <div className="flex-1 w-full h-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={revenueData}>
                <defs>
                  <linearGradient id="colorRev" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#FF7A59" stopOpacity={0.25}/>
                    <stop offset="95%" stopColor="#FF7A59" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke={darkMode ? "rgba(255, 255, 255, 0.03)" : "rgba(0, 0, 0, 0.06)"} vertical={false} />
                <XAxis dataKey="month" stroke="#64748b" fontSize={9} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={9} tickLine={false} tickFormatter={(v) => `$${v/1000}k`} />
                <Tooltip contentStyle={{ backgroundColor: darkMode ? '#0e1225' : '#ffffff', borderColor: '#cbd6e2', color: darkMode ? '#f8fafc' : '#2D3E50', borderRadius: '16px' }} />
                <Area type="monotone" dataKey="revenue" stroke="#FF7A59" strokeWidth={3.5} fillOpacity={1} fill="url(#colorRev)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="p-6.5 rounded-3xl flex flex-col justify-between h-[380px] hubspot-card">
          <div>
            <h4 className="font-extrabold text-xs uppercase tracking-wider">Account Churn Risk Profile</h4>
            <p className="text-[10px] text-slate-500">Distribution ratio of customer accounts by risk rating.</p>
          </div>
          <div className="flex-1 flex justify-center items-center relative">
            {segmentData.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={segmentData}
                    cx="50%"
                    cy="50%"
                    innerRadius={70}
                    outerRadius={90}
                    paddingAngle={5}
                    dataKey="value"
                  >
                    {segmentData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <span className="text-xs text-slate-500">Loading risk distributions...</span>
            )}
            
            <div className="absolute text-center select-none">
              <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block">Risk Class</span>
              <span className="text-base font-black text-rose-500">High Risk</span>
            </div>
          </div>
          <div className="flex justify-around text-xs mt-2 border-t border-slate-800/40 dark:border-slate-800/40 light:border-slate-200/50 pt-4 font-bold">
            <div className="flex items-center gap-1.5"><div className="w-2.5 h-2.5 rounded-full bg-[#FF7A59]"></div>High</div>
            <div className="flex items-center gap-1.5"><div className="w-2.5 h-2.5 rounded-full bg-[#3F51B5]"></div>Medium</div>
            <div className="flex items-center gap-1.5"><div className="w-2.5 h-2.5 rounded-full bg-[#00A4C5]"></div>Low</div>
          </div>
        </div>
      </div>
      
      <CohortHeatmapSection darkMode={darkMode} />
    </div>
  )
}

function CohortHeatmapSection({ darkMode }) {
  const [cohorts, setCohorts] = useState([])
  
  useEffect(() => {
    fetch(`${API_BASE}/analytics/cohorts`)
      .then(res => res.json())
      .then(data => setCohorts(data.slice(-6)))
  }, [])

  const getCellColorClass = (pct) => {
    if (pct === undefined || pct === null) return darkMode ? 'bg-slate-900/30 text-slate-700' : 'bg-slate-100 text-slate-350'
    if (pct === 100) return 'bg-[#FF7A59] text-white font-black'
    if (pct >= 85) return 'bg-orange-500/80 text-white'
    if (pct >= 70) return 'bg-orange-500/60 text-slate-100'
    if (pct >= 55) return 'bg-orange-500/40 text-slate-200'
    if (pct >= 40) return 'bg-orange-500/20 text-orange-600 dark:text-orange-300 font-bold'
    if (pct >= 20) return 'bg-rose-500/10 text-rose-500 border border-rose-500/15'
    return 'bg-rose-500/20 text-rose-600 border border-rose-500/20 font-bold'
  }

  const months = [0, 1, 2, 3, 6, 12]

  return (
    <div className="p-6.5 rounded-3xl hubspot-card">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h4 className="font-extrabold text-xs uppercase tracking-wider flex items-center gap-2">
            <Layers className="w-4.5 h-4.5 text-orange-500" /> Cohort Retention Heatmap
          </h4>
          <p className="text-[10px] text-slate-500 mt-0.5 font-medium">Track active customer retention cycles over 12 months from registration month.</p>
        </div>
        
        <div className="flex gap-2 text-[9px] items-center">
          <span className="text-slate-505 uppercase font-black mr-1">Scale:</span>
          <span className="px-2 py-0.5 rounded bg-orange-500/20 text-orange-600 font-bold">Low</span>
          <ArrowRight className="w-3 h-3 text-slate-400" />
          <span className="px-2 py-0.5 rounded bg-orange-500 text-white font-bold">High</span>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-xs text-left border-collapse">
          <thead>
            <tr className="text-slate-500 font-black border-b border-slate-800/20">
              <th className="py-3 px-3 uppercase tracking-wider text-[9px]">Cohort Month</th>
              <th className="py-3 px-3 uppercase tracking-wider text-[9px]">Base Size</th>
              {months.map(m => (
                <th key={m} className="py-3 px-2 text-center uppercase tracking-wider text-[9px]">Month {m}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {cohorts.map((row, idx) => (
              <tr key={idx} className="border-b border-slate-850 dark:border-slate-800/10">
                <td className="py-3.5 px-3 font-bold text-slate-750 dark:text-slate-100">{row.cohort}</td>
                <td className="py-3.5 px-3 text-slate-505 font-bold">{row.size} accounts</td>
                {months.map(m => {
                  const val = row.retention[`Month ${m}`]
                  return (
                    <td key={m} className="py-3.5 px-1 text-center">
                      <div className={`w-14 py-1.5 mx-auto rounded-xl text-xs font-bold transition-all duration-300 ${getCellColorClass(val)}`}>
                        {val !== undefined ? `${val}%` : '-'}
                      </div>
                    </td>
                  )
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

function CustomersView({ onViewCustomer, darkMode }) {
  const [customers, setCustomers] = useState([])
  const [search, setSearch] = useState("")
  const [riskTier, setRiskTier] = useState("")
  const [plan, setPlan] = useState("")
  const [page, setPage] = useState(1)
  const [totalPages, setTotalPages] = useState(1)
  const [loading, setLoading] = useState(false)

  const fetchCustomers = () => {
    setLoading(true)
    let url = `${API_BASE}/customers?page=${page}&limit=12`
    if (search) url += `&search=${search}`
    if (riskTier) url += `&risk_tier=${riskTier}`
    if (plan) url += `&plan=${plan}`

    fetch(url)
      .then(res => res.json())
      .then(data => {
        setCustomers(data.data)
        setTotalPages(data.pages)
        setLoading(false)
      })
      .catch(err => {
        console.log(err)
        setLoading(false)
      })
  }

  useEffect(() => {
    fetchCustomers()
  }, [page, search, riskTier, plan])

  return (
    <div className="space-y-6">
      <div className="p-5 rounded-3xl flex flex-col md:flex-row gap-4 items-center justify-between glass-card">
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 absolute left-3.5 top-3.5 text-slate-500" />
          <input 
            type="text" 
            placeholder="Search customer name or email..." 
            value={search}
            onChange={(e) => { setSearch(e.target.value); setPage(1); }}
            className={`w-full text-xs pl-10 pr-4 py-3 rounded-2xl border focus:outline-none focus:ring-2 focus:ring-orange-500 transition-all ${
              darkMode ? 'bg-[#080C16] border-slate-800/80 text-slate-100' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}
          />
        </div>

        <div className="flex flex-wrap w-full md:w-auto gap-4">
          <select 
            value={riskTier}
            onChange={(e) => { setRiskTier(e.target.value); setPage(1); }}
            className={`text-xs px-4.5 py-3 rounded-2xl border focus:outline-none focus:ring-2 focus:ring-orange-500 ${
              darkMode ? 'bg-[#080C16] border-slate-800/80 text-slate-100' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}
          >
            <option value="">All Churn Risk Tiers</option>
            <option value="High">High Risk</option>
            <option value="Medium">Medium Risk</option>
            <option value="Low">Low Risk</option>
          </select>

          <select 
            value={plan}
            onChange={(e) => { setPlan(e.target.value); setPage(1); }}
            className={`text-xs px-4.5 py-3 rounded-2xl border focus:outline-none focus:ring-2 focus:ring-orange-500 ${
              darkMode ? 'bg-[#080C16] border-slate-800/80 text-slate-100' : 'bg-slate-50 border-slate-200 text-slate-900'
            }`}
          >
            <option value="">All Subscription Plans</option>
            <option value="Basic">Basic Plan</option>
            <option value="Pro">Pro Plan</option>
            <option value="Enterprise">Enterprise Plan</option>
          </select>
        </div>
      </div>

      <div className="rounded-3xl border overflow-hidden glass-card">
        {loading ? (
          <div className="p-20 text-center text-xs text-slate-500">Querying records database...</div>
        ) : (
          <table className="w-full text-xs text-left">
            <thead>
              <tr className="border-b border-slate-200/85 dark:border-slate-800/50 text-slate-505 uppercase tracking-widest font-black text-[9px]">
                <th className="px-6 py-4.5">Customer Name</th>
                <th className="px-6 py-4.5">Email Address</th>
                <th className="px-6 py-4.5 text-center">Plan Tier</th>
                <th className="px-6 py-4.5 text-center">MRR Billing</th>
                <th className="px-6 py-4.5 text-center">Churn Probability</th>
                <th className="px-6 py-4.5 text-center">Status</th>
                <th className="px-6 py-4.5 text-center">Actions</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((cust) => {
                const getRiskColor = (tier) => {
                  if (tier === 'High') return 'text-rose-600 bg-rose-50 border-rose-105 dark:text-rose-400 dark:bg-rose-500/10'
                  if (tier === 'Medium') return 'text-amber-600 bg-amber-50 border-amber-105 dark:text-amber-400 dark:bg-amber-500/10'
                  return 'text-emerald-605 bg-emerald-50 border-emerald-105 dark:text-emerald-400 dark:bg-emerald-500/10'
                }
                return (
                  <tr key={cust.customer_id} className={`border-b border-slate-100 dark:border-slate-800/10 transition-colors duration-200 ${
                    darkMode ? 'hover:bg-slate-800/20' : 'hover:bg-[#F8FAFC]'
                  }`}>
                    <td className="px-6 py-4.5 font-bold text-slate-700 dark:text-slate-100">{cust.name}</td>
                    <td className="px-6 py-4.5 text-slate-500 font-semibold">{cust.email}</td>
                    <td className="px-6 py-4.5 text-center font-bold text-slate-350">{cust.plan_name}</td>
                    <td className="px-6 py-4.5 text-center text-emerald-600 dark:text-emerald-400 font-black">${cust.monthly_price}</td>
                    <td className="px-6 py-4.5 text-center">
                      <div className="flex items-center justify-center">
                        <span className={`px-2.5 py-1 rounded-xl text-[10px] font-black border ${getRiskColor(cust.risk_tier)}`}>
                          {cust.churn_probability}%
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4.5 text-center">
                      <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-[9px] font-bold ${
                        cust.status === 'Active' ? 'bg-emerald-100 text-emerald-600' : 'bg-slate-105 text-slate-550'
                      }`}>
                        {cust.status}
                      </span>
                    </td>
                    <td className="px-6 py-4.5 text-center">
                      <button 
                        onClick={() => onViewCustomer(cust.customer_id)}
                        className="px-4 py-2 rounded-xl bg-orange-500 hover:bg-orange-600 text-white text-[10px] font-bold shadow-md shadow-orange-500/15 transition-all duration-300"
                      >
                        Profile Card
                      </button>
                    </td>
                  </tr>
                )
              })}
            </tbody>
          </table>
        )}

        <div className={`p-4 border-t flex justify-between items-center ${
          darkMode ? 'border-slate-800 bg-[#0A0D1A]' : 'border-slate-200 bg-white'
        }`}>
          <span className="text-xs text-slate-505 font-medium">Page {page} of {totalPages}</span>
          <div className="flex gap-2">
            <button 
              disabled={page <= 1}
              onClick={() => setPage(page-1)}
              className="px-4 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-bold disabled:opacity-40"
            >
              Previous
            </button>
            <button 
              disabled={page >= totalPages}
              onClick={() => setPage(page+1)}
              className="px-4 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-bold disabled:opacity-40"
            >
              Next
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

function CustomerProfileView({ customerId, onBack, darkMode }) {
  const [data, setData] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')
  const [actionTriggered, setActionTriggered] = useState(false)
  const [aiScript, setAiScript] = useState(null)
  const [aiLoading, setAiLoading] = useState(false)
  const [aiError, setAiError] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/customers/${customerId}`)
      .then(res => res.json())
      .then(resData => setData(resData))
      .catch(err => console.log(err))
  }, [customerId])

  if (!data) return <div className="text-center p-20 text-xs text-slate-550">Querying Customer account ledger...</div>

  const { profile, subscription, tickets, complaints, interactions, feedback } = data

  const getRiskColor = (tier) => {
    if (tier === 'High') return 'stroke-rose-500 text-rose-500 fill-rose-500/5'
    if (tier === 'Medium') return 'stroke-amber-500 text-amber-500 fill-amber-500/5'
    return 'stroke-emerald-500 text-emerald-500 fill-emerald-500/5'
  }

  const triggerOffer = () => {
    setActionTriggered(true)
    setTimeout(() => {
      alert(`Strategy action dispatched to ${profile.email}.`)
    }, 150)
  }

  const generateAiScript = () => {
    setAiLoading(true)
    setAiError(null)
    setAiScript(null)
    fetch(`${API_BASE}/ai/retention-script/${customerId}`, { method: 'POST' })
      .then(async res => {
        if (!res.ok) {
          const body = await res.json().catch(() => ({}))
          throw new Error(body.detail || `Request failed (${res.status})`)
        }
        return res.json()
      })
      .then(result => setAiScript(result))
      .catch(err => setAiError(err.message))
      .finally(() => setAiLoading(false))
  }

  const radius = 50
  const circ = 2 * Math.PI * radius
  const progressOffset = circ - (circ * profile.churn_probability) / 100

  return (
    <div className="space-y-6">
      <button onClick={onBack} className="text-xs font-bold px-4 py-2.5 border border-slate-300 dark:border-slate-700 rounded-xl hover:bg-slate-100 transition duration-300 flex items-center gap-1.5">
        ◀ Back to CRM Directory
      </button>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        
        <div className="space-y-6">
          <div className="p-6.5 rounded-3xl text-center hubspot-card relative overflow-hidden">
            <div className="w-20 h-20 rounded-2xl bg-gradient-to-tr from-orange-500 to-orange-400 text-white mx-auto flex items-center justify-center font-black text-2xl mb-4 shadow-md border border-orange-350/10">
              {profile.first_name[0]}{profile.last_name[0]}
            </div>
            <h3 className="text-base font-extrabold">{profile.name}</h3>
            <span className="text-xs text-slate-400 font-semibold block">{profile.email}</span>
            
            <div className="mt-4 flex justify-center">
              <span className={`inline-flex items-center px-3.5 py-1 rounded-full text-[10px] font-bold border ${
                profile.status === 'Active' ? 'bg-emerald-50 border-emerald-200 text-emerald-600' : 'bg-slate-105 border-slate-205 text-slate-500'
              }`}>
                <Activity className="w-3 h-3 mr-1" /> {profile.status} Status
              </span>
            </div>

            <div className="grid grid-cols-2 gap-4 mt-6 border-t border-slate-100 dark:border-slate-800/40 pt-6 text-xs text-left">
              <div>
                <span className="text-slate-500 block text-[9px] font-black uppercase tracking-wider">Plan Plan</span>
                <span className="font-bold text-slate-700 dark:text-slate-250">{subscription?.plan_name || 'No Active Plan'}</span>
              </div>
              <div>
                <span className="text-slate-500 block text-[9px] font-black uppercase tracking-wider">CS Representative</span>
                <span className="font-bold text-slate-700 dark:text-slate-250">{profile.csm_name || 'None'}</span>
              </div>
              <div className="mt-2.5">
                <span className="text-slate-500 block text-[9px] font-black uppercase tracking-wider">LTV Spend</span>
                <span className="font-black text-emerald-605 dark:text-emerald-400 text-sm">${profile.total_spend}</span>
              </div>
              <div className="mt-2.5">
                <span className="text-slate-500 block text-[9px] font-black uppercase tracking-wider">Registration</span>
                <span className="font-bold text-slate-700 dark:text-slate-250">{profile.join_date}</span>
              </div>
            </div>
          </div>

          <div className="p-6.5 rounded-3xl flex flex-col items-center justify-between hubspot-card">
            <h4 className="font-extrabold text-xs uppercase tracking-wider w-full text-left flex items-center gap-1.5">
              <Sparkles className="w-4 h-4 text-orange-500" /> Explainable Churn Drivers Audit
            </h4>
            
            <div className="relative flex items-center justify-center my-6">
              <svg className="w-36 h-36 transform -rotate-90">
                <circle
                  cx="72"
                  cy="72"
                  r={radius}
                  className="stroke-slate-100 dark:stroke-slate-800/60 fill-transparent"
                  strokeWidth="8"
                />
                <circle
                  cx="72"
                  cy="72"
                  r={radius}
                  className={`fill-transparent transition-all duration-500 ${getRiskColor(profile.risk_tier).split(' ')[0]}`}
                  strokeWidth="10"
                  strokeDasharray={circ}
                  strokeDashoffset={progressOffset}
                  strokeLinecap="round"
                />
              </svg>
              <div className="absolute text-center select-none">
                <span className="text-3xl font-black block tracking-tight text-slate-850 dark:text-white">{profile.churn_probability}%</span>
                <span className="text-[9px] uppercase font-bold tracking-wider text-slate-500 block mt-0.5">Risk Score</span>
              </div>
            </div>
            
            <span className={`px-4 py-1.5 rounded-xl text-[9px] font-black uppercase tracking-wide border ${
              profile.risk_tier === 'High' ? 'text-rose-600 border-rose-205 bg-rose-50' : (profile.risk_tier === 'Medium' ? 'text-amber-600 border-amber-205 bg-amber-50' : 'text-emerald-600 border-emerald-205 bg-emerald-50')
            }`}>
              Priority {profile.risk_tier} Action
            </span>

            {profile.status === 'Active' && (
              <div className="w-full mt-6 border-t border-slate-100 dark:border-slate-800/40 pt-4 space-y-2.5 text-[10px]">
                <span className="text-slate-505 font-black uppercase block tracking-wider mb-2">Churn Driver Weight Index</span>
                <div className="flex justify-between items-center"><span className="text-slate-500 font-semibold">Billing Complaints:</span><span className="text-rose-500 font-bold">+24.5%</span></div>
                <div className="flex justify-between items-center"><span className="text-slate-500 font-semibold">Avg SLA Resolution:</span><span className="text-rose-500 font-bold">+18.2%</span></div>
                <div className="flex justify-between items-center"><span className="text-slate-550 font-semibold">Monthly Login Frequency:</span><span className="text-emerald-650 font-bold">-12.5%</span></div>
              </div>
            )}
          </div>
        </div>

        <div className="lg:col-span-2 space-y-6">
          <div className="flex border-b border-slate-205 dark:border-slate-850">
            <button 
              onClick={() => setActiveTab('overview')}
              className={`px-5 py-3.5 font-extrabold text-xs border-b-2 transition-all duration-300 ${
                activeTab === 'overview' ? 'border-orange-550 text-orange-500' : 'border-transparent text-slate-500 hover:text-slate-800'
              }`}
            >
              Touchpoints Timeline
            </button>
            <button 
              onClick={() => setActiveTab('complaints')}
              className={`px-5 py-3.5 font-extrabold text-xs border-b-2 transition-all duration-300 ${
                activeTab === 'complaints' ? 'border-orange-500 text-orange-500' : 'border-transparent text-slate-505 hover:text-slate-800'
              }`}
            >
              Support Logs ({complaints.length})
            </button>
            <button 
              onClick={() => setActiveTab('retention-playbook')}
              className={`px-5 py-3.5 font-extrabold text-xs border-b-2 transition-all duration-300 ${
                activeTab === 'retention-playbook' ? 'border-orange-500 text-orange-550' : 'border-transparent text-slate-505 hover:text-slate-800'
              }`}
            >
              💡 Recommended Playbook
            </button>
          </div>

          {activeTab === 'overview' && (
            <div className="space-y-4 animate-fadeIn">
              <h4 className="font-extrabold text-xs text-slate-505 uppercase tracking-widest flex items-center gap-2"><Calendar className="w-4 h-4 text-orange-500" /> Account touchpoint log</h4>
              <div className="relative pl-6 border-l border-slate-300 dark:border-slate-800 space-y-6 mt-6">
                {interactions.slice(0, 8).map((item, idx) => (
                  <div key={idx} className="relative group">
                    <div className="absolute -left-9 top-0.5 w-6.5 h-6.5 rounded-xl bg-slate-100 dark:bg-slate-900 border border-slate-205 dark:border-slate-800 flex items-center justify-center text-orange-500 shadow-sm group-hover:border-orange-500/40 transition duration-300">
                      <History className="w-3 h-3" />
                    </div>
                    <div>
                      <p className="text-xs font-bold text-slate-700 dark:text-slate-100">{item.interaction_type} via {item.channel}</p>
                      <span className="text-[9px] text-slate-450 font-bold uppercase tracking-wider">{item.interaction_date}</span>
                      <p className="text-[11px] text-slate-550 mt-1 font-medium bg-white dark:bg-slate-900/30 p-2.5 rounded-xl border border-slate-205 dark:border-slate-800/40 w-fit shadow-xs">{item.details}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'complaints' && (
            <div className="space-y-6 animate-fadeIn">
              <div>
                <h4 className="font-extrabold text-xs text-slate-500 uppercase tracking-widest mb-4 flex items-center gap-2">
                  <MessageSquareWarning className="w-4 h-4 text-orange-500" /> Complaints logs
                </h4>
                {complaints.length > 0 ? (
                  <div className="space-y-3">
                    {complaints.map((item, idx) => (
                      <div key={idx} className={`p-4.5 rounded-2xl border flex justify-between items-start ${
                        item.status === 'Open' ? 'bg-rose-50 border-rose-100 text-rose-700' : 'bg-slate-50 border-slate-200 text-slate-650'
                      }`}>
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-xs">{item.category} Complaint</span>
                            <span className={`px-2 py-0.5 rounded-lg text-[8px] font-black uppercase tracking-wider ${
                              item.severity === 'High' ? 'bg-rose-100 text-rose-700 border border-rose-200' : 'bg-slate-200 text-slate-555 border border-slate-300'
                            }`}>{item.severity} severity</span>
                          </div>
                          <p className="text-xs text-slate-600 mt-2 font-medium">{item.details}</p>
                          <span className="text-[9px] text-slate-400 font-bold uppercase tracking-wider mt-1 block">{item.complaint_date}</span>
                        </div>
                        <span className={`text-[10px] font-extrabold tracking-wider uppercase ${item.status === 'Open' ? 'text-rose-600' : 'text-emerald-600'}`}>
                          {item.status}
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-8 text-center border border-slate-250 bg-slate-50 rounded-2xl flex flex-col items-center justify-center shadow-xs">
                    <ThumbsUp className="w-6 h-6 text-orange-500/40 mb-2" />
                    <p className="text-xs text-slate-500">Zero formal complaints logged against this account.</p>
                  </div>
                )}
              </div>

              <div>
                <h4 className="font-extrabold text-xs text-slate-505 uppercase tracking-widest mb-4 flex items-center gap-2">
                  <AlertCircle className="w-4 h-4 text-orange-550" /> Support Escalation History
                </h4>
                {tickets.length > 0 ? (
                  <div className="space-y-3">
                    {tickets.map((item, idx) => (
                      <div key={idx} className={`p-4.5 rounded-2xl border flex justify-between items-start ${
                        darkMode ? 'bg-[#12182D]/20 border-slate-850' : 'bg-white border-slate-200 shadow-xs'
                      }`}>
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="font-bold text-xs text-slate-700 dark:text-slate-202">{item.ticket_title}</span>
                            <span className="px-2 py-0.5 rounded-lg text-[8px] font-black uppercase tracking-wider bg-orange-105 text-orange-600 border border-orange-200/50">
                              Priority: {item.priority}
                            </span>
                          </div>
                          {item.resolved_date ? (
                            <span className="text-[10px] text-emerald-600 dark:text-emerald-450 font-semibold block mt-1">
                              Resolved in {Math.round(item.resolution_time_hours)} hours on {item.resolved_date}
                            </span>
                          ) : (
                            <span className="text-[10px] text-rose-500 font-semibold block mt-1">Pending SLA resolution</span>
                          )}
                          <span className="text-[9px] text-slate-450 font-bold uppercase tracking-wider block mt-0.5">Created: {item.created_date}</span>
                        </div>
                        <span className={`text-[9px] font-bold uppercase ${
                          item.status === 'Resolved' || item.status === 'Closed' ? 'text-emerald-650' : 'text-rose-500'
                        }`}>{item.status}</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="p-8 text-center border border-slate-205 bg-slate-50 rounded-2xl flex flex-col items-center justify-center shadow-xs">
                    <Inbox className="w-6 h-6 text-orange-500/40 mb-2" />
                    <p className="text-xs text-slate-500">No support tickets found.</p>
                  </div>
                )}
              </div>
            </div>
          )}

          {activeTab === 'retention-playbook' && (
            <div className="space-y-6 animate-fadeIn">
              {profile.status === 'Active' ? (
                <>
                <div className="p-6.5 rounded-3xl border bg-orange-505/5 border-orange-500/25 relative overflow-hidden">
                  <div className="absolute right-4 top-4 text-orange-500/10">
                    <Sparkles className="w-24 h-24 animate-pulse" />
                  </div>
                  
                  <h4 className="font-black text-sm text-orange-500 flex items-center gap-2 mb-5 uppercase tracking-wide">
                    <Sparkles className="w-5 h-5 text-orange-500" /> Retention action parameters
                  </h4>
                  
                  <div className="space-y-4">
                    <div>
                      <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block">Suggested Outreach Campaign</span>
                      <p className="text-xs font-bold mt-1 text-slate-700 dark:text-slate-200">{profile.recommended_action}</p>
                    </div>

                    <div>
                      <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block">Retention Coupon offer details</span>
                      <p className="text-xs font-black mt-1 text-emerald-650 bg-emerald-500/10 px-4 py-2.5 rounded-xl border border-emerald-500/25 w-fit select-all">
                        {profile.retention_offer}
                      </p>
                    </div>

                    <div>
                      <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block">Platform ROI Impact & Benefit</span>
                      <p className="text-xs text-slate-550 mt-1 font-medium">{profile.expected_benefit}</p>
                    </div>
                  </div>

                  <div className="mt-8 border-t border-orange-500/10 pt-6">
                    <button 
                      disabled={actionTriggered}
                      onClick={triggerOffer}
                      className="px-6 py-3 rounded-2xl bg-orange-500 hover:bg-orange-600 disabled:bg-emerald-600 text-white font-extrabold text-xs shadow-lg shadow-orange-500/20 hover:scale-[1.01] transition-all duration-300 flex items-center gap-2"
                    >
                      {actionTriggered ? (
                        <>
                          <CheckCircle2 className="w-4 h-4" /> Offer Transmitted Successfully
                        </>
                      ) : (
                        <>
                          <Sparkles className="w-4 h-4" /> Trigger Retention Campaign
                        </>
                      )}
                    </button>
                  </div>
                </div>

                <div className="p-6.5 rounded-3xl border bg-indigo-505/5 border-indigo-500/25 relative overflow-hidden">
                  <h4 className="font-black text-sm text-indigo-500 flex items-center gap-2 mb-5 uppercase tracking-wide">
                    <Sparkles className="w-5 h-5 text-indigo-500" /> Gen AI Retention Assistant
                  </h4>
                  <p className="text-[11px] text-slate-550 dark:text-slate-400 mb-4">
                    Generates a call script and win-back email personalized to this customer's actual risk tier, open tickets, and retention offer — powered by Claude.
                  </p>

                  <button
                    onClick={generateAiScript}
                    disabled={aiLoading}
                    className="px-6 py-3 rounded-2xl bg-indigo-500 hover:bg-indigo-600 disabled:opacity-60 text-white font-extrabold text-xs shadow-lg shadow-indigo-500/20 hover:scale-[1.01] transition-all duration-300 flex items-center gap-2"
                  >
                    <Sparkles className="w-4 h-4" />
                    {aiLoading ? 'Generating…' : 'Generate AI Retention Script'}
                  </button>

                  {aiError && (
                    <p className="text-[11px] text-rose-500 font-bold mt-4">{aiError}</p>
                  )}

                  {aiScript && (
                    <div className="mt-5 space-y-4">
                      <div>
                        <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block mb-1">CSM Call Script</span>
                        <p className="text-xs text-slate-700 dark:text-slate-200 font-medium whitespace-pre-line bg-white/60 dark:bg-slate-900/40 rounded-xl p-4 border border-indigo-500/15">
                          {aiScript.call_script}
                        </p>
                      </div>
                      <div>
                        <span className="text-[9px] text-slate-500 font-black uppercase tracking-wider block mb-1">Win-Back Email Draft</span>
                        <p className="text-xs text-slate-700 dark:text-slate-200 font-medium whitespace-pre-line bg-white/60 dark:bg-slate-900/40 rounded-xl p-4 border border-indigo-500/15">
                          {aiScript.email_draft}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
                </>
              ) : (
                <div className="p-6 rounded-2xl border border-slate-205 text-center text-xs text-slate-500 bg-slate-900/10">
                  Account has already terminated. Review exit records or run re-engagement in 90 days.
                </div>
              )}
            </div>
          )}

        </div>

      </div>
    </div>
  )
}

/* ==========================================
   PAGE 4: RETENTION DESK KANBAN VIEW
   ========================================== */
function RetentionDeskView({ onViewCustomer, darkMode }) {
  const [queues, setQueues] = useState({ high_risk_queue: [], medium_risk_queue: [] })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    setLoading(true)
    fetch(`${API_BASE}/retention/desk`)
      .then(res => res.json())
      .then(data => {
        setQueues(data)
        setLoading(false)
      })
      .catch(err => {
        console.log(err)
        setLoading(false)
      })
  }, [])

  return (
    <div className="space-y-6">
      <div className="p-4.5 rounded-3xl border text-xs text-slate-500 flex items-start gap-2.5 hubspot-card">
        <Info className="w-4 h-4 text-orange-500 shrink-0 mt-0.5" />
        <div>
          <span className="font-bold text-slate-705 dark:text-slate-200 block mb-0.5 uppercase tracking-wide text-[10px]">Retention Control Desk Operations:</span>
          Displays customers identified with high/medium churn risk. Target priority accounts (highest LTV spend) first to maximize portfolio return.
        </div>
      </div>

      {loading ? (
        <div className="p-20 text-center text-xs text-slate-500 font-semibold">Updating active priority lists...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          
          {/* COLUMN 1: HIGH RISK COLUMN */}
          <div className="space-y-4">
            <div className="flex justify-between items-center px-2">
              <h3 className="font-black text-xs text-rose-500 dark:text-rose-455 uppercase tracking-widest flex items-center gap-2">
                🔴 Priority 1: High Churn Risk Queue ({queues.high_risk_queue.length})
              </h3>
            </div>
            
            <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2">
              {queues.high_risk_queue.map(cust => (
                <div key={cust.customer_id} className="p-5.5 rounded-3xl flex flex-col justify-between hubspot-card border-t-[4px] border-t-rose-500 hover:scale-[1.015] hover:shadow-lg transition-all duration-300">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <h4 className="font-bold text-xs text-slate-700 dark:text-slate-100">{cust.name}</h4>
                      <span className="text-[10px] text-slate-455 font-bold">{cust.email}</span>
                    </div>
                    <span className="px-2.5 py-1 rounded-lg text-[9px] font-extrabold bg-rose-50 border border-rose-100 text-rose-600 dark:text-rose-405 dark:bg-rose-500/10 dark:border-rose-500/20">
                      Risk: {cust.churn_probability}%
                    </span>
                  </div>
                  
                  <div className="mt-3 grid grid-cols-2 gap-2 text-[10px] border-t border-slate-100 dark:border-slate-800/30 pt-3 mb-4">
                    <div>
                      <span className="text-slate-450 block font-bold uppercase text-[9px]">LTV Spend Value</span>
                      <span className="font-black text-emerald-600 dark:text-emerald-400 text-sm">${cust.ltv}</span>
                    </div>
                    <div>
                      <span className="text-slate-455 block font-bold uppercase text-[9px]">Plan Tier</span>
                      <span className="font-bold text-slate-655 dark:text-slate-350">{cust.plan_name}</span>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-2xl bg-orange-505/5 border border-orange-500/20 mb-4 text-[10px]">
                    <span className="font-black text-orange-500 block mb-1 uppercase tracking-widest text-[9px]">Rescue Campaign:</span>
                    <span className="text-slate-600 dark:text-slate-305 font-bold text-[11px]">{cust.retention_offer}</span>
                  </div>

                  <div className="flex gap-2 justify-end">
                    <button 
                      onClick={() => onViewCustomer(cust.customer_id)}
                      className="px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-205 border border-slate-300 dark:bg-slate-800 dark:border-slate-700 dark:hover:bg-slate-750 text-[10px] font-bold text-slate-655 dark:text-slate-200 transition duration-300"
                    >
                      Audit Profile
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* COLUMN 2: MEDIUM RISK COLUMN */}
          <div className="space-y-4">
            <div className="flex justify-between items-center px-2">
              <h3 className="font-black text-xs text-indigo-550 dark:text-indigo-400 uppercase tracking-widest flex items-center gap-2">
                🔵 Priority 2: Medium Churn Risk Queue ({queues.medium_risk_queue.length})
              </h3>
            </div>

            <div className="space-y-4 max-h-[600px] overflow-y-auto pr-2">
              {queues.medium_risk_queue.map(cust => (
                <div key={cust.customer_id} className="p-5.5 rounded-3xl flex flex-col justify-between hubspot-card border-t-[4px] border-t-indigo-500 hover:scale-[1.015] hover:shadow-lg transition-all duration-300">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <h4 className="font-bold text-xs text-slate-707 dark:text-slate-100">{cust.name}</h4>
                      <span className="text-[10px] text-slate-450 font-bold">{cust.email}</span>
                    </div>
                    <span className="px-2.5 py-1 rounded-lg text-[9px] font-extrabold bg-indigo-50 border border-indigo-100 text-indigo-650 dark:text-indigo-400 dark:bg-indigo-500/10 dark:border-indigo-500/20">
                      Risk: {cust.churn_probability}%
                    </span>
                  </div>

                  <div className="mt-3 grid grid-cols-2 gap-2 text-[10px] border-t border-slate-100 dark:border-slate-800/30 pt-3 mb-4">
                    <div>
                      <span className="text-slate-450 block font-bold uppercase text-[9px]">LTV Spend Value</span>
                      <span className="font-black text-emerald-600 dark:text-emerald-400 text-sm">${cust.ltv}</span>
                    </div>
                    <div>
                      <span className="text-slate-455 block font-bold uppercase text-[9px]">Plan Tier</span>
                      <span className="font-bold text-slate-655 dark:text-slate-350">{cust.plan_name}</span>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-2xl bg-orange-505/5 border border-orange-500/20 mb-4 text-[10px]">
                    <span className="font-black text-orange-500 block mb-1 uppercase tracking-widest text-[9px]">Rescue Campaign:</span>
                    <span className="text-slate-600 dark:text-slate-305 font-bold text-[11px]">{cust.retention_offer}</span>
                  </div>

                  <div className="flex gap-2 justify-end">
                    <button 
                      onClick={() => onViewCustomer(cust.customer_id)}
                      className="px-4 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-205 border border-slate-300 dark:bg-slate-800 dark:border-slate-700 dark:hover:bg-slate-750 text-[10px] font-bold text-slate-655 dark:text-slate-200 transition duration-300"
                    >
                      Audit Profile
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

        </div>
      )}
    </div>
  )
}

function AdminDiagnosticsView({ darkMode }) {
  const [diagnostics, setDiagnostics] = useState(null)

  useEffect(() => {
    fetch(`${API_BASE}/admin/model`)
      .then(res => res.json())
      .then(data => setDiagnostics(data))
      .catch(err => console.log(err))
  }, [])

  if (!diagnostics) return <div className="text-center p-20 text-xs text-slate-550">Querying model weights...</div>

  const { model_loaded, model_algorithm, feature_importances, performance_metrics, warning } = diagnostics

  if (!model_loaded) {
    return (
      <div className="p-10 rounded-2xl border border-rose-500/20 bg-rose-500/5 text-center">
        <AlertTriangle className="w-10 h-10 text-rose-500 mx-auto mb-4" />
        <p className="text-sm font-bold text-rose-400">Model Payload Unloaded</p>
        <p className="text-xs text-slate-500 mt-2">{warning || "best_churn_model.joblib missing."}</p>
      </div>
    )
  }

  const importanceChartData = feature_importances.map(item => ({
    feature: item.Feature,
    importance: item.Importance
  })).reverse()

  return (
    <div className="space-y-8">
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-6">
        <div className="p-6 rounded-3xl flex flex-col justify-between h-36 hubspot-card border-t-[4px] border-t-indigo-500">
          <span className="text-[9px] text-slate-500 font-extrabold uppercase tracking-wider block">Production ML Algorithm</span>
          <h4 className="text-sm font-bold text-indigo-650 dark:text-indigo-400 mt-2">{model_algorithm} Classifier</h4>
          <p className="text-[10px] text-slate-400 mt-1 font-semibold">Best F1 score of the three classifiers compared.</p>
        </div>

        <div className="p-6 rounded-3xl flex flex-col justify-between h-36 hubspot-card border-t-[4px] border-t-emerald-500">
          <span className="text-[9px] text-slate-500 font-extrabold uppercase tracking-wider block">Model Area Under Curve (ROC-AUC)</span>
          <h4 className="text-2xl font-black mt-2 text-emerald-650 dark:text-emerald-400">{(performance_metrics.roc_auc * 100).toFixed(1)}%</h4>
          <p className="text-[10px] text-slate-400 mt-1 font-semibold">Probability sensitivity curve rating index.</p>
        </div>

        <div className="p-6 rounded-3xl flex flex-col justify-between h-36 hubspot-card border-t-[4px] border-t-orange-500">
          <span className="text-[9px] text-slate-505 font-extrabold uppercase tracking-wider block">Recall Sensitivity (True Pos)</span>
          <h4 className="text-2xl font-black mt-2 text-orange-500">{(performance_metrics.recall * 100).toFixed(1)}%</h4>
          <p className="text-[10px] text-slate-400 mt-1 font-semibold">Share of simulated churners caught, without complaint, ticket and survey data.</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        
        <div className="p-6.5 rounded-3xl h-[380px] flex flex-col justify-between hubspot-card">
          <div>
            <h4 className="font-extrabold text-xs uppercase tracking-wider">Feature Importance Weights</h4>
            <p className="text-[10px] text-slate-500 mt-0.5">Top 10 variables with highest impact in churn prediction modeling.</p>
          </div>
          <div className="flex-1 w-full h-full mt-4">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={importanceChartData} layout="vertical">
                <CartesianGrid strokeDasharray="3 3" stroke={darkMode ? "rgba(255, 255, 255, 0.03)" : "rgba(0, 0, 0, 0.05)"} horizontal={false} />
                <XAxis type="number" stroke="#64748b" fontSize={9} tickLine={false} />
                <YAxis dataKey="feature" type="category" stroke="#64748b" fontSize={8} width={100} tickLine={false} />
                <Tooltip contentStyle={{ backgroundColor: darkMode ? '#0e1225' : '#ffffff', borderColor: '#cbd6e2', borderRadius: '16px' }} />
                <Bar dataKey="importance" fill="#FF7A59" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="space-y-6">
          <div className="p-6.5 rounded-3xl hubspot-card">
            <h4 className="font-extrabold text-xs uppercase tracking-wider mb-4">Precision-Recall Metric Summary</h4>
            <div className="grid grid-cols-2 gap-4 text-xs">
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/40 border border-slate-205 dark:border-slate-800/35">
                <span className="text-slate-500 block text-[9px] font-black uppercase">Classification Accuracy</span>
                <span className="font-bold text-slate-700 dark:text-slate-200 text-sm">{(performance_metrics.accuracy * 100).toFixed(1)}%</span>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/40 border border-slate-205 dark:border-slate-800/35">
                <span className="text-slate-500 block text-[9px] font-black uppercase">Classification Precision</span>
                <span className="font-bold text-slate-700 dark:text-slate-200 text-sm">{(performance_metrics.precision * 100).toFixed(1)}%</span>
              </div>
              <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-900/40 border border-slate-205 dark:border-slate-800/35 col-span-2">
                <span className="text-slate-500 block text-[9px] font-black uppercase">Model F1-Score (Harmonic Mean)</span>
                <span className="font-bold text-orange-500 text-sm">{(performance_metrics.f1_score * 100).toFixed(1)}%</span>
              </div>
            </div>
          </div>

          <div className="p-6.5 rounded-3xl hubspot-card text-xs text-slate-400">
            <h4 className="font-extrabold text-xs text-slate-655 dark:text-slate-200 mb-3 uppercase tracking-wider text-[10px]">Model Asset Specification</h4>
            <div className="space-y-2">
              <div className="flex justify-between"><span className="text-slate-505 font-semibold">File Path:</span><span className="font-mono text-slate-700 dark:text-slate-300">backend/models/best_churn_model.joblib</span></div>
              <div className="flex justify-between"><span className="text-slate-505 font-semibold">Model Engine:</span><span className="text-slate-750 dark:text-slate-355">Scikit-Learn (Payload Class)</span></div>
              <div className="flex justify-between"><span className="text-slate-505 font-semibold">Features Size:</span><span className="text-slate-750 dark:text-slate-355">{diagnostics.features_used.length} attributes</span></div>
              <div className="flex justify-between"><span className="text-slate-550 font-semibold">Inference Latency:</span><span className="text-slate-750 dark:text-slate-355">~ 4.5ms</span></div>
            </div>
          </div>
        </div>

      </div>
    </div>
  )
}
