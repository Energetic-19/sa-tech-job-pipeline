import { useEffect, useState } from 'react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
  Legend,
} from 'recharts';
import {
  Briefcase,
  Globe,
  Code2,
  RefreshCw,
  ExternalLink,
  Filter,
  X,
} from 'lucide-react';

interface SummaryStats {
  total_jobs: number;
  remote_jobs: number;
  remote_pct: number;
  total_companies: number;
  top_skill: { skill_name: string; job_count: number } | null;
  last_run: { finished_at: string; status: string } | null;
}

interface SkillMetric {
  skill_name: string;
  job_count: number;
  pct_of_total_jobs: number;
}

interface ProvinceMetric {
  province: string;
  total_jobs: number;
  remote_jobs: number;
  avg_listed_salary: number | null;
}

interface JobItem {
  job_id: string;
  title: string;
  company_name: string;
  search_category: string;
  location_city: string | null;
  location_province: string;
  is_remote: boolean;
  redirect_url: string | null;
  created_at: string | null;
  skills: string[];
}

const CATEGORIES = [
  'All',
  'Data Engineer',
  'Python Developer',
  'Software Developer',
  'DevOps Engineer',
  'Technical Support',
];

export default function App() {
  const [stats, setStats] = useState<SummaryStats | null>(null);
  const [skills, setSkills] = useState<SkillMetric[]>([]);
  const [provinces, setProvinces] = useState<ProvinceMetric[]>([]);
  const [jobs, setJobs] = useState<JobItem[]>([]);

  const [selectedCategory, setSelectedCategory] = useState<string>('All');
  const [selectedSkill, setSelectedSkill] = useState<string | null>(null);
  const [selectedProvince, setSelectedProvince] = useState<string>('All');
  const [remoteOnly, setRemoteOnly] = useState<boolean>(false);
  const [loadingJobs, setLoadingJobs] = useState<boolean>(false);

  useEffect(() => {
    fetch('/api/stats')
      .then((res) => res.json())
      .then(setStats)
      .catch(console.error);

    fetch('/api/provinces')
      .then((res) => res.json())
      .then((data: ProvinceMetric[]) =>
        setProvinces(
          data.map((p) => ({
            ...p,
            onsite_jobs: Math.max(0, p.total_jobs - p.remote_jobs),
          }))
        )
      )
      .catch(console.error);
  }, []);

  useEffect(() => {
    const params = new URLSearchParams({ category: selectedCategory, limit: '12' });
    fetch(`/api/skills?${params}`)
      .then((res) => res.json())
      .then(setSkills)
      .catch(console.error);
  }, [selectedCategory]);

  useEffect(() => {
    setLoadingJobs(true);
    const params = new URLSearchParams({ limit: '25' });
    if (selectedSkill) params.set('skill', selectedSkill);
    if (selectedProvince !== 'All') params.set('province', selectedProvince);
    if (remoteOnly) params.set('remote_only', 'true');

    fetch(`/api/jobs?${params}`)
      .then((res) => res.json())
      .then(setJobs)
      .catch(console.error)
      .finally(() => setLoadingJobs(false));
  }, [selectedSkill, selectedProvince, remoteOnly]);

  const clearFilters = () => {
    setSelectedSkill(null);
    setSelectedProvince('All');
    setRemoteOnly(false);
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      {/* Header */}
      <header className="border-b border-slate-800 bg-slate-900/70 backdrop-blur">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-4 px-6 py-5 sm:flex-row sm:items-center">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white">
              SA Tech Job Market Analytics
            </h1>
            <p className="text-sm text-slate-400">
              Live South African tech demand powered by Python, PostgreSQL & Adzuna API
            </p>
          </div>
          {stats?.last_run && (
            <div className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-900 px-3 py-1.5 text-xs text-slate-400">
              <RefreshCw className="h-3.5 w-3.5 text-emerald-400" />
              <span>
                Last Sync:{' '}
                {new Date(stats.last_run.finished_at).toLocaleDateString('en-ZA', {
                  day: 'numeric',
                  month: 'short',
                  year: 'numeric',
                })}
              </span>
            </div>
          )}
        </div>
      </header>

      <main className="mx-auto max-w-7xl space-y-8 px-6 py-8">
        {/* KPI Cards */}
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-xs font-medium uppercase tracking-wider">
                Jobs Tracked
              </span>
              <Briefcase className="h-4 w-4 text-sky-400" />
            </div>
            <p className="mt-2 text-3xl font-bold text-white">
              {stats?.total_jobs ?? '—'}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Across {stats?.total_companies ?? '—'} hiring companies
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-xs font-medium uppercase tracking-wider">
                Remote Share
              </span>
              <Globe className="h-4 w-4 text-emerald-400" />
            </div>
            <p className="mt-2 text-3xl font-bold text-white">
              {stats ? `${stats.remote_pct}%` : '—'}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              {stats?.remote_jobs ?? 0} remote-friendly listings
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-xs font-medium uppercase tracking-wider">
                #1 Tech Skill
              </span>
              <Code2 className="h-4 w-4 text-violet-400" />
            </div>
            <p className="mt-2 text-3xl font-bold text-white">
              {stats?.top_skill?.skill_name ?? '—'}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              Mentioned in {stats?.top_skill?.job_count ?? 0} listings
            </p>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
            <div className="flex items-center justify-between text-slate-400">
              <span className="text-xs font-medium uppercase tracking-wider">
                Top Tech Hub
              </span>
              <Filter className="h-4 w-4 text-amber-400" />
            </div>
            <p className="mt-2 text-3xl font-bold text-white">
              {provinces[0]?.province ?? '—'}
            </p>
            <p className="mt-1 text-xs text-slate-400">
              {provinces[0]?.total_jobs ?? 0} active listings
            </p>
          </div>
        </section>

        {/* Charts Section */}
        <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Skills Demand Chart */}
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <div className="mb-4 flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
              <div>
                <h2 className="text-lg font-semibold text-white">
                  Most Requested Technical Skills
                </h2>
                <p className="text-xs text-slate-400">
                  Click any bar to filter matching job listings below
                </p>
              </div>
              <select
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-800 px-3 py-1.5 text-xs text-slate-200 focus:border-sky-500 focus:outline-none"
              >
                {CATEGORIES.map((cat) => (
                  <option key={cat} value={cat}>
                    {cat}
                  </option>
                ))}
              </select>
            </div>

            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={skills}
                  layout="vertical"
                  margin={{ top: 5, right: 20, left: 20, bottom: 5 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis type="number" stroke="#94a3b8" fontSize={12} />
                  <YAxis
                    type="category"
                    dataKey="skill_name"
                    stroke="#cbd5e1"
                    fontSize={12}
                    width={90}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      borderColor: '#334155',
                      borderRadius: '8px',
                    }}
                  />
                  <Bar
                    dataKey="job_count"
                    name="Job Mentions"
                    fill="#38bdf8"
                    radius={[0, 4, 4, 0]}
                    className="cursor-pointer"
                    onClick={(data) => {
                      if (data?.skill_name) {
                        setSelectedSkill((prev) =>
                          prev === data.skill_name ? null : data.skill_name
                        );
                      }
                    }}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Provincial Breakdown Chart */}
          <div className="rounded-xl border border-slate-800 bg-slate-900 p-6">
            <div className="mb-4">
              <h2 className="text-lg font-semibold text-white">
                Jobs by Province (On-Site vs. Remote)
              </h2>
              <p className="text-xs text-slate-400">
                Click a province bar to filter the job feed
              </p>
            </div>

            <div className="h-80 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart
                  data={provinces}
                  margin={{ top: 5, right: 20, left: 0, bottom: 35 }}
                >
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis
                    dataKey="province"
                    stroke="#94a3b8"
                    fontSize={11}
                    angle={-25}
                    textAnchor="end"
                    interval={0}
                  />
                  <YAxis stroke="#94a3b8" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0f172a',
                      borderColor: '#334155',
                      borderRadius: '8px',
                    }}
                  />
                  <Legend
                    wrapperStyle={{ paddingTop: '12px', fontSize: '12px' }}
                  />
                  <Bar
                    dataKey="onsite_jobs"
                    name="On-Site / Hybrid"
                    stackId="a"
                    fill="#6366f1"
                    className="cursor-pointer"
                    onClick={(data) => {
                      if (data?.province) {
                        setSelectedProvince((prev) =>
                          prev === data.province ? 'All' : data.province
                        );
                      }
                    }}
                  />
                  <Bar
                    dataKey="remote_jobs"
                    name="Remote"
                    stackId="a"
                    fill="#10b981"
                    radius={[4, 4, 0, 0]}
                    className="cursor-pointer"
                    onClick={(data) => {
                      if (data?.province) {
                        setSelectedProvince((prev) =>
                          prev === data.province ? 'All' : data.province
                        );
                      }
                    }}
                  />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </section>

        {/* Filtered Job Listings Feed */}
        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <div className="mb-5 flex flex-wrap items-center justify-between gap-4">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-lg font-semibold text-white">
                Matching Job Listings
              </h2>
              {selectedSkill && (
                <span className="inline-flex items-center gap-1 rounded-full bg-sky-500/20 px-3 py-1 text-xs font-medium text-sky-300">
                  Skill: {selectedSkill}
                  <button onClick={() => setSelectedSkill(null)}>
                    <X className="h-3 w-3" />
                  </button>
                </span>
              )}
              {selectedProvince !== 'All' && (
                <span className="inline-flex items-center gap-1 rounded-full bg-indigo-500/20 px-3 py-1 text-xs font-medium text-indigo-300">
                  Province: {selectedProvince}
                  <button onClick={() => setSelectedProvince('All')}>
                    <X className="h-3 w-3" />
                  </button>
                </span>
              )}
              {(selectedSkill || selectedProvince !== 'All' || remoteOnly) && (
                <button
                  onClick={clearFilters}
                  className="text-xs text-slate-400 underline hover:text-white"
                >
                  Reset all
                </button>
              )}
            </div>

            <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-300">
              <input
                type="checkbox"
                checked={remoteOnly}
                onChange={(e) => setRemoteOnly(e.target.checked)}
                className="rounded border-slate-700 bg-slate-800 text-emerald-500"
              />
              Remote-only listings
            </label>
          </div>

          {loadingJobs ? (
            <p className="py-8 text-center text-sm text-slate-400">
              Loading listings...
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead className="border-b border-slate-800 text-xs uppercase text-slate-400">
                  <tr>
                    <th className="pb-3 pr-4">Role & Company</th>
                    <th className="pb-3 pr-4">Location</th>
                    <th className="pb-3 pr-4">Detected Skills</th>
                    <th className="pb-3 text-right">Link</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {jobs.map((job) => (
                    <tr key={job.job_id} className="hover:bg-slate-800/40">
                      <td className="py-3.5 pr-4">
                        <div className="font-medium text-white">{job.title}</div>
                        <div className="text-xs text-slate-400">
                          {job.company_name} • {job.search_category}
                        </div>
                      </td>
                      <td className="py-3.5 pr-4 text-xs text-slate-300">
                        <div>
                          {job.location_city
                            ? `${job.location_city}, ${job.location_province}`
                            : job.location_province}
                        </div>
                        {job.is_remote && (
                          <span className="mt-1 inline-block rounded bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-medium text-emerald-300">
                            Remote
                          </span>
                        )}
                      </td>
                      <td className="py-3.5 pr-4">
                        <div className="flex flex-wrap gap-1">
                          {job.skills.length > 0 ? (
                            job.skills.map((s) => (
                              <span
                                key={s}
                                onClick={() => setSelectedSkill(s)}
                                className="cursor-pointer rounded bg-slate-800 px-2 py-0.5 text-xs text-sky-300 hover:bg-slate-700"
                              >
                                {s}
                              </span>
                            ))
                          ) : (
                            <span className="text-xs text-slate-500">—</span>
                          )}
                        </div>
                      </td>
                      <td className="py-3.5 text-right">
                        {job.redirect_url && (
                          <a
                            href={job.redirect_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-xs font-medium text-sky-400 hover:text-sky-300"
                          >
                            View <ExternalLink className="h-3.5 w-3.5" />
                          </a>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </main>
    </div>
  );
}
