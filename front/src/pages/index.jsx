import Layout from "./Layout.jsx";

import Dashboard from "./Dashboard";

import TaskList from "./TaskList";

import TaskBoard from "./TaskBoard";

import MyTasks from "./MyTasks";

import Projects from "./Projects";

import Reports from "./Reports";

import TaskDetail from "./TaskDetail";

import Profile from "./Profile";

import Leaderboard from "./Leaderboard";

import Settings from "./Settings";

import Notifications from "./Notifications";

import ChallengeManagement from "./ChallengeManagement";

import ChallengeDetail from "./ChallengeDetail";
import Login from "./Login";
import Register from "./Register";
import ForgotPassword from "./ForgotPassword";
import ProtectedRoute from "@/components/common/ProtectedRoute";
import AdminProtectedRoute from "@/components/common/AdminProtectedRoute";

import { BrowserRouter as Router, Route, Routes, useLocation, Navigate } from 'react-router-dom';

const PAGES = {
    
    Dashboard: Dashboard,
    
    TaskList: TaskList,
    
    TaskBoard: TaskBoard,
    
    MyTasks: MyTasks,
    
    Projects: Projects,
    
    Reports: Reports,
    
    TaskDetail: TaskDetail,
    
    Profile: Profile,
    
    Leaderboard: Leaderboard,
    
    Settings: Settings,
    
    Notifications: Notifications,
    
    ChallengeManagement: ChallengeManagement,
    
    ChallengeDetail: ChallengeDetail,
    
}

function _getCurrentPage(url) {
    if (url.endsWith('/')) {
        url = url.slice(0, -1);
    }
    let urlLastPart = url.split('/').pop();
    if (urlLastPart.includes('?')) {
        urlLastPart = urlLastPart.split('?')[0];
    }

    const pageName = Object.keys(PAGES).find(page => page.toLowerCase() === urlLastPart.toLowerCase());
    return pageName || Object.keys(PAGES)[0];
}

// Create a wrapper component that uses useLocation inside the Router context
function PagesContent() {
    const location = useLocation();
    const currentPage = _getCurrentPage(location.pathname);
    
    return (
        <Routes>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
            <Route path="/forgot-password" element={<ForgotPassword />} />
            <Route path="/" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Dashboard />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Dashboard" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Dashboard />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/TaskList" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <TaskList />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/TaskBoard" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <TaskBoard />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/MyTasks" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <MyTasks />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Projects" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Projects />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Reports" element={
                <AdminProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Reports />
                    </Layout>
                </AdminProtectedRoute>
            } />
            <Route path="/TaskDetail" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <TaskDetail />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Profile" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Profile />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Leaderboard" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Leaderboard />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Settings" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Settings />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/Notifications" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <Notifications />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/ChallengeManagement" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <ChallengeManagement />
                    </Layout>
                </ProtectedRoute>
            } />
            <Route path="/ChallengeDetail" element={
                <ProtectedRoute>
                    <Layout currentPageName={currentPage}>
                        <ChallengeDetail />
                    </Layout>
                </ProtectedRoute>
            } />
        </Routes>
    );
}

export default function Pages() {
    return (
        <Router>
            <PagesContent />
        </Router>
    );
}