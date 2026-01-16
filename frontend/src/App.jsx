import { useState, useEffect } from 'react'
import axios from 'axios'
import { Send, Bell, Loader2, RotateCcw, CheckCircle2, AlertCircle } from 'lucide-react'

function App() {
    const [notifications, setNotifications] = useState([])
    const [loading, setLoading] = useState(true)
    const [submitting, setSubmitting] = useState(false)
    const [formData, setFormData] = useState({
        recipient: '',
        channel: 'email',
        subject: '',
        message: ''
    })

    const fetchNotifications = async () => {
        try {
            const response = await axios.get('/api/notifications/')
            setNotifications(response.data.results)
            setLoading(false)
        } catch (error) {
            console.error('Error fetching notifications:', error)
            setLoading(false)
        }
    }

    useEffect(() => {
        fetchNotifications()
        const interval = setInterval(fetchNotifications, 5000) // Poll every 5 seconds
        return () => clearInterval(interval)
    }, [])

    const handleSubmit = async (e) => {
        e.preventDefault()
        setSubmitting(true)
        try {
            await axios.post('/api/notifications/', formData)
            setFormData({ ...formData, subject: '', message: '' })
            fetchNotifications()
        } catch (error) {
            console.error('Error creating notification:', error)
        } finally {
            setSubmitting(false)
        }
    }

    const handleRetry = async (id) => {
        try {
            await axios.post(`/api/notifications/${id}/retry/`)
            fetchNotifications()
        } catch (error) {
            console.error('Error retrying notification:', error)
        }
    }

    const getStatusIcon = (status) => {
        switch (status) {
            case 'sent': return <CheckCircle2 className="w-4 h-4 text-emerald-400" />
            case 'failed': return <AlertCircle className="w-4 h-4 text-rose-400" />
            case 'processing': return <Loader2 className="w-4 h-4 animate-spin text-blue-400" />
            default: return <Bell className="w-4 h-4 text-amber-400" />
        }
    }

    return (
        <div className="container">
            <header>
                <h1>Notification Center</h1>
                <p className="text-slate-400 mb-8">Robust multi-channel notification delivery system</p>
            </header>

            <div className="main-layout">
                <aside>
                    <div className="card">
                        <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
                            <Send className="w-5 h-5 text-blue-400" /> Send Notification
                        </h2>
                        <form onSubmit={handleSubmit} className="space-y-4">
                            <div>
                                <label className="block text-sm font-medium text-slate-400 mb-2">Recipient</label>
                                <input
                                    type="email"
                                    placeholder="hello@example.com"
                                    value={formData.recipient}
                                    onChange={e => setFormData({ ...formData, recipient: e.target.value })}
                                    required
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-400 mb-2">Channel</label>
                                <select
                                    value={formData.channel}
                                    onChange={e => setFormData({ ...formData, channel: e.target.value })}
                                >
                                    <option value="email">Email Service</option>
                                    <option value="websocket">Real-time WebSocket</option>
                                </select>
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-400 mb-2">Subject</label>
                                <input
                                    type="text"
                                    placeholder="Enter subject"
                                    value={formData.subject}
                                    onChange={e => setFormData({ ...formData, subject: e.target.value })}
                                    required
                                />
                            </div>
                            <div>
                                <label className="block text-sm font-medium text-slate-400 mb-2">Message</label>
                                <textarea
                                    rows="4"
                                    placeholder="Write your message here..."
                                    value={formData.message}
                                    onChange={e => setFormData({ ...formData, message: e.target.value })}
                                    required
                                ></textarea>
                            </div>
                            <button type="submit" disabled={submitting} className="w-full justify-center py-3">
                                {submitting ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                                {submitting ? 'Processing...' : 'Broadcast Notification'}
                            </button>
                        </form>
                    </div>
                </aside>

                <main>
                    <div className="flex justify-between items-center mb-6">
                        <h2 className="text-xl font-semibold flex items-center gap-2">
                            <Bell className="w-5 h-5 text-indigo-400" /> Live Feed
                        </h2>
                        <button onClick={fetchNotifications} className="bg-slate-800/50 hover:bg-slate-800 px-4 py-2 text-sm border-slate-700">
                            <RotateCcw className="w-4 h-4" /> Sync
                        </button>
                    </div>

                    {loading ? (
                        <div className="flex justify-center p-20">
                            <Loader2 className="w-10 h-10 animate-spin text-blue-500/50" />
                        </div>
                    ) : (
                        <div className="notifications-grid">
                            {notifications.map(notif => (
                                <div key={notif.id} className="notification-card">
                                    <div className="flex flex-col h-full">
                                        <div className="flex justify-between items-start mb-3">
                                            <span className={`status-badge status-${notif.status}`}>
                                                {notif.status}
                                            </span>
                                            <div className="flex items-center gap-1.5 text-xs text-slate-500">
                                                {getStatusIcon(notif.status)}
                                                {new Date(notif.created_at).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                            </div>
                                        </div>

                                        <h3 className="font-semibold text-lg mb-1 truncate" title={notif.subject}>
                                            {notif.subject}
                                        </h3>
                                        <p className="text-xs text-slate-400 mb-4 flex items-center gap-1">
                                            <span className="opacity-60">{notif.channel} ➜</span> {notif.recipient}
                                        </p>

                                        <div className="bg-slate-950/40 p-3 rounded-xl border border-slate-800/50 text-sm leading-relaxed text-slate-300 flex-grow mb-4">
                                            {notif.message}
                                        </div>

                                        <div className="mt-auto flex justify-between items-center">
                                            {notif.status === 'failed' ? (
                                                <button
                                                    onClick={() => handleRetry(notif.id)}
                                                    className="text-xs py-1.5 px-3 bg-rose-500/10 text-rose-400 border border-rose-500/20 hover:bg-rose-500/20 rounded-lg transition-colors"
                                                >
                                                    <RotateCcw className="w-3.5 h-3.5" /> Re-attempt
                                                </button>
                                            ) : (
                                                <div />
                                            )}

                                            {notif.error_message && (
                                                <div className="group relative">
                                                    <AlertCircle className="w-4 h-4 text-rose-500 cursor-help" />
                                                    <div className="absolute bottom-full right-0 mb-2 w-48 bg-rose-950 text-rose-200 text-[10px] p-2 rounded-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none border border-rose-900 shadow-xl">
                                                        {notif.error_message}
                                                    </div>
                                                </div>
                                            )}
                                        </div>
                                    </div>
                                </div>
                            ))}
                            {notifications.length === 0 && (
                                <div className="col-span-full text-center py-20 bg-slate-900/20 rounded-3xl border-2 border-dashed border-slate-800">
                                    <Bell className="w-12 h-12 text-slate-700 mx-auto mb-4" />
                                    <p className="text-slate-500 font-medium">No activity captured yet</p>
                                    <p className="text-slate-600 text-sm mt-1">Try broadcasting your first notification</p>
                                </div>
                            )}
                        </div>
                    )}
                </main>
            </div>
        </div>
    )
}

export default App
