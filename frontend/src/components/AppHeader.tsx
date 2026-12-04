import { useState } from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import {
  BrainCircuit,
  LogOut,
  Menu,
  X,
  Compass,
  LayoutDashboard,
  Map,
  Mic,
  ChevronDown,
  Settings,
  Sparkles,
  CalendarCheck,
  Bell,
  GraduationCap,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useProfile } from '../context/ProfileContext';

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/career-guidance', label: 'Career Guidance', icon: GraduationCap },
  { to: '/recommendations', label: 'Career Matches', icon: Sparkles },
  { to: '/assessment', label: 'Assessment', icon: Compass },
  { to: '/roadmap', label: 'Roadmap', icon: Map },
  { to: '/today', label: 'Learning', icon: CalendarCheck },
];

export default function AppHeader() {
  const { user, signOut } = useAuth();
  const { profile, setupNeeded } = useProfile();
  const navigate = useNavigate();
  const { pathname, search } = useLocation();

  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [profileDropdownOpen, setProfileDropdownOpen] = useState(false);

  const isCounselorActive =
    pathname === '/ai-counselor' ||
    (pathname === '/assessment' && (search.includes('mode=counselor') || search.includes('counselor')));

  const checkIsActive = (to: string) => {
    if (to === '/assessment?mode=counselor' || to === '/ai-counselor') {
      return isCounselorActive;
    }
    if (to === '/dashboard') {
      return pathname === '/dashboard';
    }
    if (to === '/career-guidance') {
      return pathname === '/career-guidance' || pathname === '/after10th';
    }
    if (to === '/recommendations') {
      return pathname === '/recommendations' || pathname === '/career-matches';
    }
    if (to === '/assessment') {
      return pathname === '/assessment' && !isCounselorActive;
    }
    if (to === '/roadmap') {
      return pathname.startsWith('/roadmap');
    }
    if (to === '/today') {
      return pathname.startsWith('/today');
    }
    return pathname === to;
  };

  const handleSignOut = async () => {
    await signOut();
    navigate('/login', { replace: true });
  };

  const username = user?.email ? user.email.split('@')[0] : 'Student';
  const initial = username.charAt(0).toUpperCase();

  return (
    <header className="bg-white border-b border-[#E2E8F0] sticky top-0 z-40 shadow-[0_1px_2px_rgba(20,43,74,0.02)]">
      <div className="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 h-16 flex items-center justify-between gap-2 sm:gap-4">
        {/* Brand Logo & Title */}
        <Link to="/dashboard" className="flex items-center gap-2 sm:gap-2.5 min-w-0 group">
          <div className="w-8 h-8 sm:w-9 sm:h-9 rounded-xl bg-[#142B4A] text-white flex items-center justify-center shadow-xs group-hover:bg-[#0E1F36] transition-colors shrink-0">
            <BrainCircuit className="w-4.5 h-4.5 sm:w-5 sm:h-5 text-[#168C89]" />
          </div>
          <div className="flex flex-col min-w-0">
            <span className="font-extrabold text-[#172638] text-xs sm:text-sm tracking-tight flex items-center gap-1.5 truncate">
              <span className="truncate">Personal Career Counselor</span>
              <span className="text-[10px] font-bold uppercase tracking-wider text-[#168C89] bg-[#EAF5F4] px-1.5 py-0.5 rounded border border-[#C5E6E4] hidden md:inline">
                AI SaaS
              </span>
            </span>
            <span className="text-[11px] text-[#64748B] font-medium -mt-0.5 hidden sm:inline truncate">
              Evidence Intelligence & Statutory Pathways
            </span>
          </div>
        </Link>

        {/* Desktop Navigation */}
        <nav className="hidden lg:flex items-center gap-1 text-xs font-semibold" aria-label="Main navigation">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = checkIsActive(item.to);
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={`inline-flex items-center gap-2 px-3 py-2 rounded-xl transition-all duration-150 ${
                  isActive
                    ? 'bg-[#EAF5F4] text-[#168C89] font-bold border border-[#C5E6E4] shadow-2xs'
                    : 'text-[#64748B] hover:text-[#172638] hover:bg-[#F1F5F9] border border-transparent'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-[#168C89]' : 'text-[#94A3B8]'}`} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}

          {/* Dedicated AI Counselor Action */}
          <NavLink
            to="/assessment?mode=counselor"
            className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-xl transition-all duration-150 font-bold ml-1 ${
              isCounselorActive
                ? 'bg-[#EAF5F4] text-[#168C89] font-bold border border-[#C5E6E4] shadow-2xs'
                : 'text-[#168C89] hover:text-[#116A68] hover:bg-[#EAF5F4] border border-transparent hover:border-[#C5E6E4]'
            }`}
          >
            <Mic className="w-3.5 h-3.5 text-[#168C89]" />
            <span>AI Counselor</span>
          </NavLink>
        </nav>

        {/* User Account Menu & Controls */}
        <div className="flex items-center gap-1.5 sm:gap-2.5 shrink-0">
          {/* Notification Alert Bell */}
          <button
            type="button"
            className="relative p-2 rounded-xl text-[#64748B] hover:text-[#172638] hover:bg-[#F1F5F9] transition-colors cursor-pointer"
            aria-label="Notifications"
          >
            <Bell className="w-4 h-4" />
            <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-amber-500 ring-2 ring-white" />
          </button>

          {/* User Profile Menu */}
          <div className="relative">
            <button
              type="button"
              onClick={() => setProfileDropdownOpen(!profileDropdownOpen)}
              className="flex items-center gap-2 p-1 pl-1.5 pr-2.5 rounded-xl border border-[#E2E8F0] hover:border-[#CBD5E1] bg-white hover:bg-[#F8FAFC] transition-all text-xs font-semibold cursor-pointer focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89]"
              aria-expanded={profileDropdownOpen}
            >
              <div className="w-6 h-6 rounded-lg bg-[#142B4A] text-white flex items-center justify-center font-bold text-xs uppercase shrink-0">
                {initial}
              </div>
              <span className="text-[#172638] font-bold hidden sm:inline max-w-[120px] truncate">
                {username}
              </span>
              <ChevronDown className="w-3.5 h-3.5 text-[#64748B]" />
            </button>

            {/* Dropdown Menu */}
            {profileDropdownOpen && (
              <>
                <div
                  className="fixed inset-0 z-40"
                  onClick={() => setProfileDropdownOpen(false)}
                />
                <div className="absolute right-0 mt-2 w-64 bg-white rounded-2xl shadow-xl border border-[#E2E8F0] z-50 p-2 text-xs divide-y divide-[#E2E8F0] animate-in fade-in duration-100">
                  <div className="px-3 py-2.5">
                    <p className="font-bold text-[#172638] truncate">{username}</p>
                    <p className="text-[#64748B] text-[11px] truncate">{user?.email}</p>
                    {profile?.targetRole && (
                      <div className="mt-2 pt-2 border-t border-[#E2E8F0]">
                        <span className="text-[10px] text-[#64748B] uppercase font-bold tracking-wider block">Target Goal</span>
                        <span className="font-semibold text-[#142B4A] text-xs truncate block">{profile.targetRole}</span>
                      </div>
                    )}
                  </div>

                  <div className="py-1">
                    <Link
                      to="/onboarding"
                      onClick={() => setProfileDropdownOpen(false)}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[#172638] hover:bg-[#F1F5F9] transition-colors font-medium"
                    >
                      <Settings className="w-4 h-4 text-[#64748B]" />
                      <span>Edit Onboarding Profile</span>
                    </Link>
                    <Link
                      to="/assessment"
                      onClick={() => setProfileDropdownOpen(false)}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[#172638] hover:bg-[#EAF5F4] transition-colors font-medium"
                    >
                      <Sparkles className="w-4 h-4 text-[#168C89]" />
                      <span>Career Assessment</span>
                    </Link>
                    <Link
                      to="/discover-interests"
                      onClick={() => setProfileDropdownOpen(false)}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-[#172638] hover:bg-[#EAF5F4] transition-colors font-medium"
                    >
                      <Sparkles className="w-4 h-4 text-[#168C89]" />
                      <span>Discover What You Enjoy</span>
                    </Link>
                  </div>

                  <div className="pt-1">
                    <button
                      type="button"
                      onClick={handleSignOut}
                      className="w-full flex items-center gap-2.5 px-3 py-2 rounded-xl text-rose-600 hover:bg-rose-50 transition-colors font-bold cursor-pointer"
                    >
                      <LogOut className="w-4 h-4" />
                      <span>Sign out</span>
                    </button>
                  </div>
                </div>
              </>
            )}
          </div>

          {/* Mobile Menu Toggle Button */}
          <button
            type="button"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="lg:hidden p-2 rounded-xl text-[#64748B] hover:text-[#172638] hover:bg-[#F1F5F9] transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#168C89]"
            aria-label="Toggle mobile navigation menu"
          >
            {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Drawer */}
      {mobileMenuOpen && (
        <div className="lg:hidden border-t border-[#E2E8F0] bg-white px-4 py-3 space-y-1 text-sm font-semibold animate-in slide-in-from-top-2 duration-150">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = checkIsActive(item.to);
            return (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setMobileMenuOpen(false)}
                className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl transition-colors ${
                  isActive
                    ? 'bg-[#EAF5F4] text-[#168C89] font-bold border border-[#C5E6E4]'
                    : 'text-[#64748B] hover:text-[#172638] hover:bg-[#F1F5F9]'
                }`}
              >
                <Icon className={`w-4 h-4 ${isActive ? 'text-[#168C89]' : 'text-[#94A3B8]'}`} />
                <span>{item.label}</span>
              </NavLink>
            );
          })}

          <NavLink
            to="/assessment?mode=counselor"
            onClick={() => setMobileMenuOpen(false)}
            className={`flex items-center gap-3 px-3.5 py-2.5 rounded-xl font-bold transition-colors ${
              isCounselorActive
                ? 'bg-[#EAF5F4] text-[#168C89] border border-[#C5E6E4]'
                : 'text-[#168C89] hover:bg-[#EAF5F4]'
            }`}
          >
            <Mic className="w-4 h-4 text-[#168C89]" />
            <span>AI Voice Counselor</span>
          </NavLink>

          <button
            type="button"
            onClick={handleSignOut}
            className="w-full flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-rose-600 hover:bg-rose-50 font-bold transition-colors text-left border-t border-[#E2E8F0] mt-2 pt-2"
          >
            <LogOut className="w-4 h-4 text-rose-500" />
            <span>Sign out ({username})</span>
          </button>
        </div>
      )}

      {/* Database Setup Warning Notice if applicable */}
      {setupNeeded && (
        <div className="bg-amber-50 border-t border-amber-200 text-amber-900 text-xs font-medium px-6 py-2 text-center flex items-center justify-center gap-2">
          <span>Database not set up yet — run migrations in Supabase SQL editor to save profile data.</span>
        </div>
      )}
    </header>
  );
}
