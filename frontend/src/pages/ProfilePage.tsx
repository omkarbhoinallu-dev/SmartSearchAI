import React, { useEffect, useState } from 'react'
import { CheckCircle2, Plus, Save, Trash2 } from 'lucide-react'
import { AppLayout } from '@/layouts/AppLayout'
import { candidateApi } from '@/services/api'
import type { CandidateProfile, CandidateSkill } from '@/types'
import { useAuth } from '@/context/AuthContext'
import { Button } from '@/components/ui/Button'
import { Card } from '@/components/ui/Card'
import { Input, Select, Textarea } from '@/components/ui/Input'
import { Progress } from '@/components/ui/Progress'
import { Badge } from '@/components/ui/Badge'
import { Skeleton } from '@/components/ui/Skeleton'

export function ProfilePage() {
  const { refreshUser } = useAuth()
  const [profile, setProfile] = useState<CandidateProfile | null>(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<string | null>(null)

  const [fullName, setFullName] = useState('')
  const [headline, setHeadline] = useState('')
  const [bio, setBio] = useState('')
  const [experienceLevel, setExperienceLevel] = useState('Entry')
  const [yearsOfExp, setYearsOfExp] = useState('0')
  const [education, setEducation] = useState('')
  const [preferredRolesText, setPreferredRolesText] = useState('')
  const [preferredLocationsText, setPreferredLocationsText] = useState('')
  const [expectedSalaryMin, setExpectedSalaryMin] = useState('')
  const [expectedSalaryMax, setExpectedSalaryMax] = useState('')
  const [employmentTypePref, setEmploymentTypePref] = useState('Full-time')
  const [workModePref, setWorkModePref] = useState('Any')
  const [skills, setSkills] = useState<CandidateSkill[]>([])

  const [newSkillName, setNewSkillName] = useState('')
  const [newSkillProf, setNewSkillProf] = useState('Intermediate')
  const [newSkillYears, setNewSkillYears] = useState('1')

  useEffect(() => {
    const load = async () => {
      setLoading(true)
      try {
        const data = await candidateApi.getProfile()
        setProfile(data)
        setFullName(data.full_name)
        setHeadline(data.headline || '')
        setBio(data.bio || '')
        setExperienceLevel(data.experience_level)
        setYearsOfExp(String(data.years_of_experience))
        setEducation(data.education || '')
        setPreferredRolesText(data.preferred_roles.join(', '))
        setPreferredLocationsText(data.preferred_locations.join(', '))
        setExpectedSalaryMin(data.expected_salary_min ? String(data.expected_salary_min) : '')
        setExpectedSalaryMax(data.expected_salary_max ? String(data.expected_salary_max) : '')
        setEmploymentTypePref(data.employment_type_preference)
        setWorkModePref(data.work_mode_preference)
        setSkills(data.skills)
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const handleAddSkill = () => {
    const cleaned = newSkillName.trim()
    if (!cleaned) return
    if (skills.some((s) => s.skill_name.toLowerCase() === cleaned.toLowerCase())) return
    setSkills((prev) => [
      ...prev,
      {
        skill_name: cleaned,
        proficiency: newSkillProf,
        years: parseFloat(newSkillYears) || 1,
      },
    ])
    setNewSkillName('')
  }

  const handleRemoveSkill = (name: string) => {
    setSkills((prev) => prev.filter((s) => s.skill_name !== name))
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setMessage(null)
    try {
      const updated = await candidateApi.updateProfile({
        full_name: fullName,
        headline: headline || null,
        bio: bio || null,
        experience_level: experienceLevel,
        years_of_experience: parseFloat(yearsOfExp) || 0,
        education: education || null,
        preferred_roles: preferredRolesText
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        preferred_locations: preferredLocationsText
          .split(',')
          .map((s) => s.trim())
          .filter(Boolean),
        expected_salary_min: expectedSalaryMin ? parseInt(expectedSalaryMin, 10) : null,
        expected_salary_max: expectedSalaryMax ? parseInt(expectedSalaryMax, 10) : null,
        employment_type_preference: employmentTypePref,
        work_mode_preference: workModePref,
        skills,
      })
      setProfile(updated)
      setSkills(updated.skills)
      await refreshUser()
      setMessage('Profile updated! Your AI recommendations and hybrid match scores are now refreshed.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <AppLayout>
      <div className="mx-auto max-w-4xl space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold tracking-tight">Candidate Profile</h1>
            <p className="text-sm text-muted-foreground">
              Keep your skills and preferences up to date for accurate hybrid ranking.
            </p>
          </div>
          {profile && (
            <div className="w-48 space-y-1">
              <div className="flex justify-between text-xs font-medium">
                <span>Completion</span>
                <span className="text-primary">{profile.profile_completion}%</span>
              </div>
              <Progress value={profile.profile_completion} />
            </div>
          )}
        </div>

        {message && (
          <div className="flex items-center gap-2 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 className="h-4 w-4" /> {message}
          </div>
        )}

        {loading ? (
          <Skeleton className="h-96 w-full" />
        ) : (
          <form onSubmit={handleSave} className="space-y-6">
            <Card className="space-y-4 p-6">
              <h2 className="text-base font-semibold">Personal & Background Information</h2>
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Full Name</label>
                  <Input value={fullName} onChange={(e) => setFullName(e.target.value)} required />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Email</label>
                  <Input value={profile?.email || ''} disabled />
                </div>
                <div className="space-y-1.5 sm:col-span-2">
                  <label className="text-xs font-medium">Headline</label>
                  <Input
                    value={headline}
                    onChange={(e) => setHeadline(e.target.value)}
                    placeholder="e.g. Python & Machine Learning Engineer"
                  />
                </div>
                <div className="space-y-1.5 sm:col-span-2">
                  <label className="text-xs font-medium">Education</label>
                  <Input
                    value={education}
                    onChange={(e) => setEducation(e.target.value)}
                    placeholder="e.g. B.Tech in Computer Science"
                  />
                </div>
                <div className="space-y-1.5 sm:col-span-2">
                  <label className="text-xs font-medium">Bio / Career Summary</label>
                  <Textarea
                    value={bio}
                    onChange={(e) => setBio(e.target.value)}
                    placeholder="Describe your projects, interests, and engineering focus..."
                  />
                </div>
              </div>
            </Card>

            <Card className="space-y-4 p-6">
              <h2 className="text-base font-semibold">Technical Skills</h2>
              <div className="flex flex-wrap gap-2">
                {skills.map((skill) => (
                  <Badge key={skill.skill_name} variant="default" className="py-1 pl-2.5 pr-1.5">
                    <span>
                      {skill.skill_name} · {skill.proficiency} ({skill.years}y)
                    </span>
                    <button
                      type="button"
                      onClick={() => handleRemoveSkill(skill.skill_name)}
                      className="ml-1 rounded p-0.5 hover:bg-primary/20"
                      aria-label={`Remove ${skill.skill_name}`}
                    >
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </Badge>
                ))}
                {skills.length === 0 && (
                  <p className="text-xs text-muted-foreground">No skills added yet.</p>
                )}
              </div>

              <div className="grid gap-2.5 sm:grid-cols-4">
                <Input
                  value={newSkillName}
                  onChange={(e) => setNewSkillName(e.target.value)}
                  placeholder="Skill (e.g. Python, FastAPI)"
                  className="sm:col-span-2"
                />
                <Select value={newSkillProf} onChange={(e) => setNewSkillProf(e.target.value)}>
                  <option value="Beginner">Beginner</option>
                  <option value="Intermediate">Intermediate</option>
                  <option value="Advanced">Advanced</option>
                  <option value="Expert">Expert</option>
                </Select>
                <div className="flex gap-2">
                  <Input
                    type="number"
                    step="0.5"
                    min="0"
                    value={newSkillYears}
                    onChange={(e) => setNewSkillYears(e.target.value)}
                    placeholder="Years"
                  />
                  <Button type="button" variant="outline" onClick={handleAddSkill}>
                    <Plus className="h-4 w-4" />
                  </Button>
                </div>
              </div>
            </Card>

            <Card className="space-y-4 p-6">
              <h2 className="text-base font-semibold">Experience & Job Preferences</h2>
              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Experience Level</label>
                  <Select
                    value={experienceLevel}
                    onChange={(e) => setExperienceLevel(e.target.value)}
                  >
                    <option value="Entry">Entry / Fresh Graduate</option>
                    <option value="Junior">Junior</option>
                    <option value="Mid">Mid-level</option>
                    <option value="Senior">Senior</option>
                    <option value="Lead">Lead</option>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Years of Experience</label>
                  <Input
                    type="number"
                    step="0.5"
                    min="0"
                    value={yearsOfExp}
                    onChange={(e) => setYearsOfExp(e.target.value)}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Preferred Roles (comma separated)</label>
                  <Input
                    value={preferredRolesText}
                    onChange={(e) => setPreferredRolesText(e.target.value)}
                    placeholder="AI Engineer, Python Developer"
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Preferred Locations (comma separated)</label>
                  <Input
                    value={preferredLocationsText}
                    onChange={(e) => setPreferredLocationsText(e.target.value)}
                    placeholder="Pune, Bengaluru, Remote"
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Employment Type</label>
                  <Select
                    value={employmentTypePref}
                    onChange={(e) => setEmploymentTypePref(e.target.value)}
                  >
                    <option value="Full-time">Full-time</option>
                    <option value="Internship">Internship</option>
                    <option value="Part-time">Part-time</option>
                    <option value="Contract">Contract</option>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Work Mode Preference</label>
                  <Select value={workModePref} onChange={(e) => setWorkModePref(e.target.value)}>
                    <option value="Any">Any</option>
                    <option value="Remote">Remote</option>
                    <option value="Hybrid">Hybrid</option>
                    <option value="On-site">On-site</option>
                  </Select>
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Expected Min Salary (USD)</label>
                  <Input
                    type="number"
                    min="0"
                    value={expectedSalaryMin}
                    onChange={(e) => setExpectedSalaryMin(e.target.value)}
                  />
                </div>
                <div className="space-y-1.5">
                  <label className="text-xs font-medium">Expected Max Salary (USD)</label>
                  <Input
                    type="number"
                    min="0"
                    value={expectedSalaryMax}
                    onChange={(e) => setExpectedSalaryMax(e.target.value)}
                  />
                </div>
              </div>
            </Card>

            <div className="flex justify-end">
              <Button type="submit" size="lg" disabled={saving}>
                <Save className="h-4 w-4" /> {saving ? 'Saving Profile...' : 'Save Changes'}
              </Button>
            </div>
          </form>
        )}
      </div>
    </AppLayout>
  )
}
