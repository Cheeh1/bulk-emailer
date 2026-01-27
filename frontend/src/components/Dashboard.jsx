import React, { useState, useEffect } from 'react';
import { Play, TrendingUp, Users, CheckCircle, AlertTriangle, XCircle, Clock } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { startSending, getStatus, getTemplates } from '../services/api';
import { cn } from '../lib/utils';

const StatCard = ({ title, value, icon: Icon, color, subtext }) => (
    <Card>
        <CardContent className="p-6">
            <div className="flex items-center justify-between space-y-0 pb-2">
                <p className="text-sm font-medium text-text-muted">{title}</p>
                <Icon className={cn("h-4 w-4", color)} />
            </div>
            <div className="text-2xl font-bold text-white">{value}</div>
            {subtext && <p className="text-xs text-text-muted mt-1">{subtext}</p>}
        </CardContent>
    </Card>
);

const Dashboard = () => {
    const [stats, setStats] = useState({
        sent: 0,
        skipped: 0,
        errors: 0,
        total: 0,
        status: 'idle',
        error_msg: null
    });

    const [templates, setTemplates] = useState([]);
    const [selectedTemplate, setSelectedTemplate] = useState('');
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        // Poll status
        const interval = setInterval(fetchStatus, 2000);
        fetchTemplates();
        return () => clearInterval(interval);
    }, []);

    const fetchStatus = async () => {
        try {
            const data = await getStatus();
            setStats(data);
        } catch (err) {
            // console.error(err);
        }
    };

    const fetchTemplates = async () => {
        try {
            const data = await getTemplates();
            setTemplates(data);
        } catch (err) {
            console.error(err);
        }
    };

    const handleStart = async () => {
        if (!selectedTemplate) {
            alert('Please select a template first');
            return;
        }
        setLoading(true);
        try {
            await startSending(selectedTemplate);
            // Status will update via polling
        } catch (err) {
            alert('Failed to start sending: ' + err.response?.data?.detail || err.message);
        } finally {
            setLoading(false);
        }
    };

    // Calculate progress
    const progress = stats.total > 0 ? ((stats.sent + stats.skipped + stats.errors) / stats.total) * 100 : 0;

    return (
        <div className="space-y-6">
            {/* Overview Cards */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <StatCard
                    title="Total Sent"
                    value={stats.sent}
                    icon={CheckCircle}
                    color="text-green-500"
                    subtext={stats.total > 0 ? `${((stats.sent / stats.total) * 100).toFixed(1)}% Success Rate` : null}
                />
                <StatCard
                    title="Skipped"
                    value={stats.skipped}
                    icon={AlertTriangle}
                    color="text-yellow-500"
                />
                <StatCard
                    title="Errors"
                    value={stats.errors}
                    icon={XCircle}
                    color="text-red-500"
                />
                <StatCard
                    title="Total Processed"
                    value={stats.sent + stats.skipped + stats.errors}
                    icon={TrendingUp}
                    color="text-primary"
                    subtext={`of ${stats.total} leads`}
                />
            </div>

            <div className="grid gap-4 md:grid-cols-7">
                {/* Main Control Panel */}
                <Card className="col-span-4">
                    <CardHeader>
                        <CardTitle>Campaign Control</CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-4">
                            <div className="space-y-2">
                                <label className="text-sm font-medium text-text-muted">Select Template</label>
                                <select
                                    className="w-full bg-black/20 border border-white/10 rounded-lg p-2 text-white outline-none focus:ring-1 focus:ring-primary"
                                    value={selectedTemplate}
                                    onChange={(e) => setSelectedTemplate(e.target.value)}
                                    disabled={stats.status === 'sending'}
                                >
                                    <option value="">-- Choose a template --</option>
                                    {templates.map(t => (
                                        <option key={t.name} value={t.name}>{t.name}</option>
                                    ))}
                                </select>
                            </div>

                            <div className="pt-4">
                                {stats.status === 'sending' ? (
                                    <div className="space-y-2">
                                        <div className="flex justify-between text-sm text-text-muted">
                                            <span>Sending in progress...</span>
                                            <span>{Math.round(progress)}%</span>
                                        </div>
                                        <div className="h-2 w-full bg-white/5 rounded-full overflow-hidden">
                                            <div
                                                className="h-full bg-primary transition-all duration-500"
                                                style={{ width: `${progress}%` }}
                                            />
                                        </div>
                                        <p className="text-xs text-text-muted text-center pt-2">
                                            Check terminal logs for detailed output
                                        </p>
                                    </div>
                                ) : (
                                    <Button
                                        className="w-full py-6 text-lg"
                                        onClick={handleStart}
                                        disabled={loading || !selectedTemplate || stats.status === 'sending'}
                                    >
                                        <Play className="w-5 h-5 mr-2 fill-current" />
                                        Start Campaign
                                    </Button>
                                )}
                            </div>

                            {stats.status === 'error' && (
                                <div className="p-3 bg-red-500/10 border border-red-500/20 rounded-lg text-red-500 text-sm">
                                    Error: {stats.error_msg || "An unknown error occurred"}
                                </div>
                            )}
                            {stats.status === 'completed' && (
                                <div className="p-3 bg-green-500/10 border border-green-500/20 rounded-lg text-green-500 text-sm flex items-center justify-center">
                                    <CheckCircle className="w-4 h-4 mr-2" />
                                    Campaign Completed Successfully!
                                </div>
                            )}
                        </div>
                    </CardContent>
                </Card>

                {/* Status / Log Placeholder */}
                <Card className="col-span-3">
                    <CardHeader>
                        <CardTitle className="flex items-center gap-2">
                            <Clock className="w-5 h-5 text-text-muted" />
                            Latest Activity
                        </CardTitle>
                    </CardHeader>
                    <CardContent>
                        <div className="space-y-2 text-sm text-text-muted">
                            {stats.status === 'idle' && <p>Ready to start.</p>}
                            {stats.status === 'sending' && <p className="text-primary animate-pulse">Sending emails...</p>}
                            {stats.status === 'completed' && <p>Finished.</p>}

                            <div className="mt-4 pt-4 border-t border-white/5">
                                <div className="flex justify-between py-1">
                                    <span>Status</span>
                                    <span className="text-white capitalize">{stats.status}</span>
                                </div>
                            </div>
                        </div>
                    </CardContent>
                </Card>
            </div>
        </div>
    );
};

export default Dashboard;
