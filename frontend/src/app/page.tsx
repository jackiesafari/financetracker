'use client';

import { useState, useRef, useEffect } from 'react';
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, LineChart, Line } from 'recharts';
import { format, parseISO, startOfMonth, endOfMonth, eachDayOfInterval } from 'date-fns';
import { useAuth } from './contexts/AuthContext';
import AuthModal from './components/AuthModal';
import UserProfile from './components/UserProfile';

interface Transaction {
  date: string;
  description: string;
  amount: number;
  transaction_type?: string;
  predicted_category?: string;
}

export default function Dashboard() {
  const { user, isAuthenticated, isLoading, login, token } = useAuth();
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState<string>('');
  const [showAuthModal, setShowAuthModal] = useState(false);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Load user's transactions on authentication
  useEffect(() => {
    if (isAuthenticated && token) {
      loadUserTransactions();
    }
  }, [isAuthenticated, token]);

  const loadUserTransactions = async () => {
    try {
      const response = await fetch('http://localhost:8001/api/v1/transactions/', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      if (response.ok) {
        const data = await response.json();
        setTransactions(data);
      }
    } catch (error) {
      console.error('Error loading transactions:', error);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file || !token) return;

    setUploading(true);
    setUploadStatus('Uploading and parsing file...');

    const formData = new FormData();
    formData.append('file', file);

    try {
      // Upload and parse file with authentication
      const uploadResponse = await fetch('http://localhost:8001/api/v1/transactions/upload', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`
        },
        body: formData,
      });

      if (!uploadResponse.ok) {
        if (uploadResponse.status === 403) {
          throw new Error('❌ Email verification required! Please verify your email address first (see banner above).');
        }
        throw new Error(`Upload failed: ${uploadResponse.statusText}`);
      }

      const uploadResult = await uploadResponse.json();
      console.log('Upload result:', uploadResult);
      
      // Set transactions immediately after successful upload
      setTransactions(uploadResult);
      setUploadStatus(`Successfully uploaded ${uploadResult.length} transactions!`);

      // Try to categorize transactions (optional)
      try {
        setUploadStatus('Categorizing transactions...');
        const categorizeResponse = await fetch('http://localhost:8001/api/v1/categorize/predict-bulk', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({
            transactions: uploadResult
          }),
        });

        if (categorizeResponse.ok) {
          const categorizeResult = await categorizeResponse.json();
          if (categorizeResult.transactions && categorizeResult.transactions.length > 0) {
            setTransactions(categorizeResult.transactions);
            setUploadStatus(`Successfully processed and categorized ${categorizeResult.transactions.length} transactions!`);
          }
        }
      } catch (categorizeError) {
        console.log('Categorization failed, using uploaded transactions:', categorizeError);
        // Keep the uploaded transactions even if categorization fails
      }

    } catch (error) {
      console.error('Upload error:', error);
      setUploadStatus(`Error: ${error instanceof Error ? error.message : 'Upload failed'}`);
    } finally {
      setUploading(false);
      // Clear the file input
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  const handleChooseFiles = () => {
    if (!isAuthenticated) {
      setShowAuthModal(true);
      return;
    }
    fileInputRef.current?.click();
  };

  const handleAuthSuccess = (newToken: string, userData: any) => {
    login(newToken, userData);
  };

  const totalBalance = transactions.reduce((sum, t) => {
    if (t.transaction_type === 'income') return sum + t.amount;
    if (t.transaction_type === 'expense') return sum - t.amount;
    return sum;
  }, 0);
  const income = transactions.filter(t => t.transaction_type === 'income').reduce((sum, t) => sum + t.amount, 0);
  const expenses = transactions.filter(t => t.transaction_type === 'expense').reduce((sum, t) => sum + t.amount, 0);

  // Auto-train ML model on first load
  useEffect(() => {
    const trainModel = async () => {
      try {
        await fetch('http://localhost:8001/api/v1/categorize/train-default', {
          method: 'POST'
        });
      } catch (error) {
        console.log('ML model training skipped:', error);
      }
    };
    trainModel();
  }, []);

  // Show loading state
  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  // Show login prompt if not authenticated
  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="max-w-md w-full bg-white rounded-lg shadow-lg p-8">
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Finance Tracker</h1>
            <p className="text-gray-600">AI-powered personal finance management</p>
          </div>
          
          <div className="space-y-4">
            <button
              onClick={() => setShowAuthModal(true)}
              className="w-full bg-blue-600 text-white py-3 px-4 rounded-md hover:bg-blue-700 transition-colors"
            >
              Sign In to Continue
            </button>
            
            <p className="text-sm text-gray-500 text-center">
              Track your expenses, analyze spending patterns, and get AI-powered insights
            </p>
          </div>
        </div>

        <AuthModal
          isOpen={showAuthModal}
          onClose={() => setShowAuthModal(false)}
          onAuthSuccess={handleAuthSuccess}
        />
      </div>
    );
  }

  // Prepare chart data
  const categoryData = transactions.reduce((acc: {[key: string]: number}, transaction) => {
    if (transaction.transaction_type === 'expense') { // Only expenses for category breakdown
      const category = transaction.predicted_category || 'other';
      acc[category] = (acc[category] || 0) + transaction.amount;
    }
    return acc;
  }, {});

  const categoryChartData = Object.entries(categoryData).map(([name, value]) => ({
    name: name.charAt(0).toUpperCase() + name.slice(1),
    value: Number(value.toFixed(2)),
    percentage: ((value / expenses) * 100).toFixed(1)
  })).sort((a, b) => b.value - a.value);

  // Daily spending trend
  const dailySpending = transactions
    .filter(t => t.transaction_type === 'expense')
    .reduce((acc: {[key: string]: number}, transaction) => {
      const date = transaction.date;
      acc[date] = (acc[date] || 0) + transaction.amount;
      return acc;
    }, {});

  const trendData = Object.entries(dailySpending)
    .map(([date, amount]) => ({
      date,
      amount: Number(amount.toFixed(2)),
      formattedDate: format(parseISO(date), 'MMM dd')
    }))
    .sort((a, b) => a.date.localeCompare(b.date));

  // Monthly comparison (mock data for demo)
  const monthlyData = [
    { month: 'Dec', income: income * 0.8, expenses: expenses * 0.9 },
    { month: 'Jan', income: income, expenses: expenses }
  ];

  // Chart colors
  const COLORS = [
    '#3B82F6', '#EF4444', '#10B981', '#F59E0B', 
    '#8B5CF6', '#F97316', '#06B6D4', '#84CC16', '#EC4899'
  ];

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900" suppressHydrationWarning>
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-8">
          <div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">Finance Tracker</h1>
            <p className="text-gray-600 dark:text-gray-400">Welcome back, {user?.username}!</p>
          </div>
          <UserProfile />
        </div>

        {/* Email Verification Banner */}
        {user && !user.is_verified && (
          <div className="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-8">
            <div className="flex">
              <div className="flex-shrink-0">
                <svg className="h-5 w-5 text-yellow-400" viewBox="0 0 20 20" fill="currentColor">
                  <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
                </svg>
              </div>
              <div className="ml-3">
                <p className="text-sm text-yellow-700">
                  <strong>Email Verification Required:</strong> You must verify your email address before uploading bank statements.
                  <br />
                  <span className="text-xs mt-1 block">
                    📧 Check your email for verification link, or contact support if you didn't receive it.
                  </span>
                </p>
                <div className="mt-2">
                  <button
                    onClick={async () => {
                      try {
                        await fetch('http://localhost:8001/api/v1/auth/resend-verification', {
                          method: 'POST',
                          headers: {
                            'Content-Type': 'application/json',
                            'Authorization': `Bearer ${token}`
                          },
                          body: JSON.stringify({ email: user.email })
                        });
                        alert('Verification email sent! Check your email inbox.');
                      } catch (error) {
                        alert('Failed to send verification email. Please try again.');
                      }
                    }}
                    className="text-sm bg-yellow-100 text-yellow-800 px-3 py-1 rounded-md hover:bg-yellow-200"
                  >
                    📧 Resend Verification Email
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">Total Balance</h3>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">${totalBalance.toFixed(2)}</p>
          </div>
          
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">Expenses</h3>
            <p className="text-2xl font-bold text-red-600">${expenses.toFixed(2)}</p>
          </div>
          
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">Income</h3>
            <p className="text-2xl font-bold text-green-600">${income.toFixed(2)}</p>
          </div>
          
          <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
            <h3 className="text-sm font-medium text-gray-500 dark:text-gray-400">Transactions</h3>
            <p className="text-2xl font-bold text-gray-900 dark:text-white">{transactions.length}</p>
          </div>
        </div>

        {/* File Upload Section */}
        <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow mb-8">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">Upload Bank Statement</h2>
          
          <div className="flex items-center space-x-4">
            <button
              onClick={handleChooseFiles}
              disabled={uploading}
              className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {uploading ? 'Uploading...' : 'Choose File'}
            </button>
            
            <input
              ref={fileInputRef}
              type="file"
              accept=".csv,.pdf,.xlsx,.xls"
              onChange={handleFileUpload}
              className="hidden"
            />
            
            <span className="text-sm text-gray-600 dark:text-gray-400">
              Supported: CSV, PDF, Excel
            </span>
          </div>
          
          {uploadStatus && (
            <div className="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-md">
              <p className="text-sm text-blue-800">{uploadStatus}</p>
            </div>
          )}
        </div>

        {/* Charts Section */}
        {transactions.length > 0 && (
          <div className="mb-8">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">Analytics</h2>
            
            <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-6 mb-8">
              
              {/* Category Breakdown Pie Chart */}
              <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow col-span-1">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Spending by Category</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <PieChart>
                    <Pie
                      data={categoryChartData}
                      cx="50%"
                      cy="50%"
                      innerRadius={40}
                      outerRadius={80}
                      paddingAngle={2}
                      dataKey="value"
                    >
                      {categoryChartData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                      ))}
                    </Pie>
                    <Tooltip 
                      formatter={(value: any, name: any) => [`$${value}`, name]}
                      labelFormatter={(label) => `${label}`}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>

              {/* Daily Spending Trend */}
              <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow col-span-1">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Daily Spending Trend</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <LineChart data={trendData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis 
                      dataKey="formattedDate" 
                      tick={{ fontSize: 12 }}
                    />
                    <YAxis tick={{ fontSize: 12 }} />
                    <Tooltip 
                      formatter={(value: any) => [`$${value}`, 'Spending']}
                      labelFormatter={(label) => `Date: ${label}`}
                    />
                    <Line 
                      type="monotone" 
                      dataKey="amount" 
                      stroke="#3B82F6" 
                      strokeWidth={2}
                      dot={{ fill: '#3B82F6', strokeWidth: 2, r: 4 }}
                    />
                  </LineChart>
                </ResponsiveContainer>
            </div>

            {/* Monthly Comparison */}
              <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow col-span-1">
                <h3 className="text-lg font-semibold text-gray-900 dark:text-white mb-4">Monthly Comparison</h3>
                <ResponsiveContainer width="100%" height={250}>
                  <BarChart data={monthlyData}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip 
                      formatter={(value: any, name: any) => [`$${value}`, name]}
                    />
                    <Bar dataKey="income" fill="#10B981" name="Income" />
                    <Bar dataKey="expenses" fill="#EF4444" name="Expenses" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        )}

        {/* Transactions List */}
        {transactions.length > 0 && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow">
            <div className="px-6 py-4 border-b border-gray-200 dark:border-gray-700">
              <h2 className="text-xl font-semibold text-gray-900 dark:text-white">Recent Transactions</h2>
            </div>
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200 dark:divide-gray-700">
                <thead className="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">Date</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">Description</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">Category</th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 dark:text-gray-300 uppercase tracking-wider">Amount</th>
                  </tr>
                </thead>
                <tbody className="bg-white dark:bg-gray-800 divide-y divide-gray-200 dark:divide-gray-700">
                {transactions.slice(0, 10).map((transaction, index) => (
                    <tr key={index}>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                        {format(parseISO(transaction.date), 'MMM dd, yyyy')}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900 dark:text-white">
                        {transaction.description}
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500 dark:text-gray-400">
                        {transaction.predicted_category || 'Uncategorized'}
                      </td>
                      <td className={`px-6 py-4 whitespace-nowrap text-sm font-medium ${
                        transaction.transaction_type === 'income' ? 'text-green-600' : 'text-red-600'
                      }`}>
                      ${transaction.amount.toFixed(2)}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
              </div>
          </div>
        )}
      </div>

      <AuthModal
        isOpen={showAuthModal}
        onClose={() => setShowAuthModal(false)}
        onAuthSuccess={handleAuthSuccess}
      />
    </div>
  );
}
