import { useEffect, useMemo, useState } from 'react';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js';
import { Line } from 'react-chartjs-2';
import api from './api';
import './App.css';

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const ALL_TABS = [
  { id: 'stock', label: 'Остатки' },
  { id: 'receiving', label: 'Приемка' },
  { id: 'picking', label: 'Комплектация (FEFO)' },
  { id: 'writeoff', label: 'Списание' },
  { id: 'forecast', label: 'Прогноз спроса' },
  { id: 'plan', label: 'План закупок' },
];

function getAllowedTabs(user) {
  if (!user) return [];
  if (user.is_superuser || user.role === 'Системный администратор') {
    return ALL_TABS;
  }
  if (user.role === 'Складской персонал') {
    return ALL_TABS.filter((t) => ['stock', 'receiving', 'picking', 'writeoff'].includes(t.id));
  }
  if (user.role === 'Сотрудник коммерческого отдела') {
    return ALL_TABS.filter((t) => ['stock', 'forecast', 'plan'].includes(t.id));
  }
  if (user.role === 'Руководитель') {
    return ALL_TABS.filter((t) => ['plan', 'writeoff', 'forecast', 'stock'].includes(t.id));
  }
  return ALL_TABS.filter((t) => t.id === 'stock');
}

function getFkId(val) {
  if (val && typeof val === 'object') return val.id;
  return val;
}

function getStatusBadgeClass(statusText) {
  if (statusText === 'Заблокирован') return 'badge badge-danger';
  if (statusText === 'Списан' || statusText === 'Отгружен') return 'badge badge-neutral';
  if (statusText === 'В комплектации') return 'badge badge-warn';
  return 'badge badge-ok';
}

function extractError(err) {
  const data = err?.response?.data;
  if (!data) return err?.message || 'Ошибка соединения с сервером.';
  if (typeof data === 'string') return data;
  if (data.error) return data.error;
  if (data.detail) return data.detail;
  return Object.entries(data)
    .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join(', ') : v}`)
    .join('; ');
}

export default function App() {
  const [user, setUser] = useState(null);
  const [activeTab, setActiveTab] = useState('stock');
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [authError, setAuthError] = useState('');
  const [loading, setLoading] = useState(false);

  const [products, setProducts] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [locations, setLocations] = useState([]);
  const [batches, setBatches] = useState([]);
  const [fefoBatches, setFefoBatches] = useState([]);
  const [forecasts, setForecasts] = useState([]);
  const [recommendations, setRecommendations] = useState([]);

  const [notice, setNotice] = useState({ type: '', text: '' });
  const [searchQuery, setSearchQuery] = useState('');
  const [statusFilter, setStatusFilter] = useState('Все');

  const [newBatch, setNewBatch] = useState({
    product: '',
    supplier: '',
    location: '',
    batch_number: '',
    quantity: '',
    production_date: new Date().toISOString().slice(0, 10),
    expiry_date: '',
  });

  const [confirmWriteOff, setConfirmWriteOff] = useState(null);
  const [writeOffReason, setWriteOffReason] = useState('Истечение срока годности при проверке партии');

  const [selectedProductId, setSelectedProductId] = useState('');
  const [horizonDays, setHorizonDays] = useState(14);
  const [mlBusy, setMlBusy] = useState(false);

  const allowedTabs = useMemo(() => getAllowedTabs(user), [user]);

  const productMap = useMemo(() => {
    const map = {};
    products.forEach((p) => {
      map[p.id] = p;
    });
    return map;
  }, [products]);

  const locationMap = useMemo(() => {
    const map = {};
    locations.forEach((l) => {
      map[l.id] = `${l.zone} / ${l.rack} / ${l.cell}`;
    });
    return map;
  }, [locations]);

  const loadAllData = async () => {
    setLoading(true);
    try {
      const [prodRes, supRes, locRes, batchRes, fefoRes, fcRes, recRes] = await Promise.all([
        api.get('products/'),
        api.get('suppliers/'),
        api.get('locations/'),
        api.get('batches/'),
        api.get('batches/fefo/'),
        api.get('forecasts/'),
        api.get('recommendations/'),
      ]);

      setProducts(prodRes.data);
      setSuppliers(supRes.data);
      setLocations(locRes.data);
      setBatches(batchRes.data);
      setFefoBatches(fefoRes.data);
      setForecasts(fcRes.data);
      setRecommendations(recRes.data);

      if (prodRes.data.length > 0 && !selectedProductId) {
        setSelectedProductId(String(prodRes.data[0].id));
      }
      setNewBatch((prev) => ({
        ...prev,
        product: prev.product || (prodRes.data[0] ? String(prodRes.data[0].id) : ''),
        supplier: prev.supplier || (supRes.data[0] ? String(supRes.data[0].id) : ''),
        location: prev.location || (locRes.data[0] ? String(locRes.data[0].id) : ''),
      }));
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const token = localStorage.getItem('token');
    if (!token) return;
    api
      .get('me/')
      .then((res) => {
        setUser(res.data);
        const tabs = getAllowedTabs(res.data);
        if (tabs.length > 0) setActiveTab(tabs[0].id);
        loadAllData();
      })
      .catch(() => {
        localStorage.removeItem('token');
      });
  }, []);

  const handleLogin = async (e) => {
    e.preventDefault();
    setAuthError('');
    try {
      const res = await api.post('login/', { username, password });
      localStorage.setItem('token', res.data.token);
      setUser(res.data);
      const tabs = getAllowedTabs(res.data);
      if (tabs.length > 0) setActiveTab(tabs[0].id);
      setPassword('');
      await loadAllData();
    } catch (err) {
      setAuthError(extractError(err));
    }
  };

  const handleLogout = () => {
    localStorage.removeItem('token');
    setUser(null);
    setNotice({ type: '', text: '' });
  };

  const handleCreateBatch = async (e) => {
    e.preventDefault();
    setNotice({ type: '', text: '' });
    if (newBatch.expiry_date <= newBatch.production_date) {
      setNotice({ type: 'error', text: 'Дата окончания срока годности должна быть позже даты изготовления.' });
      return;
    }
    try {
      await api.post('batches/', {
        product: Number(newBatch.product),
        supplier: Number(newBatch.supplier),
        location: Number(newBatch.location),
        batch_number: newBatch.batch_number.trim(),
        quantity: Number(newBatch.quantity),
        production_date: newBatch.production_date,
        expiry_date: newBatch.expiry_date,
        status: 'На хранении',
      });
      setNotice({ type: 'success', text: `Партия ${newBatch.batch_number} успешно зарегистрирована.` });
      setNewBatch((prev) => ({ ...prev, batch_number: '', quantity: '', expiry_date: '' }));
      await loadAllData();
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    }
  };

  const handleShipBatch = async (batchId) => {
    setNotice({ type: '', text: '' });
    try {
      const res = await api.post(`batches/${batchId}/ship/`);
      setNotice({ type: 'success', text: res.data.message || 'Партия отгружена.' });
      await loadAllData();
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
      await loadAllData();
    }
  };

  const handleConfirmWriteOff = async () => {
    if (!confirmWriteOff) return;
    setNotice({ type: '', text: '' });
    try {
      const res = await api.post(`batches/${confirmWriteOff.id}/write_off/`, {
        reason: writeOffReason,
      });
      setNotice({ type: 'success', text: res.data.message || 'Списание подтверждено.' });
      setConfirmWriteOff(null);
      await loadAllData();
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    }
  };

  const handleRunForecast = async () => {
    setMlBusy(true);
    setNotice({ type: 'info', text: 'Выполняется расчет прогноза спроса и плана закупок...' });
    try {
      const res = await api.post('forecasts/run/', { horizon_days: Number(horizonDays) });
      const summary = (res.data.results || [])
        .map((r) => `ID ${r.product_id}: MAPE ${r.mape}%, к закупке ${r.recommended_qty} ед.`)
        .join(' | ');
      setNotice({ type: 'success', text: `Прогноз обновлен. ${summary}` });
      await loadAllData();
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    } finally {
      setMlBusy(false);
    }
  };

  const handleUploadCsv = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setNotice({ type: '', text: '' });
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post('sales-history/upload_csv/', formData);
      setNotice({ type: 'success', text: `Загружено записей продаж: ${res.data.created}.` });
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    } finally {
      e.target.value = '';
    }
  };

  const handleApproveRec = async (recId) => {
    setNotice({ type: '', text: '' });
    try {
      const res = await api.post(`recommendations/${recId}/approve/`);
      setNotice({ type: 'success', text: res.data.message || 'Закупка согласована.' });
      await loadAllData();
    } catch (err) {
      setNotice({ type: 'error', text: extractError(err) });
    }
  };

  const filteredBatches = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    return batches.filter((b) => {
      const prodName = (productMap[getFkId(b.product)]?.name || '').toLowerCase();
      const number = (b.batch_number || '').toLowerCase();
      const matchesSearch = !q || prodName.includes(q) || number.includes(q);
      const matchesStatus = statusFilter === 'Все' || b.status === statusFilter;
      return matchesSearch && matchesStatus;
    });
  }, [batches, productMap, searchQuery, statusFilter]);

  const blockedBatches = useMemo(() => {
    const todayStr = new Date().toISOString().slice(0, 10);
    return batches.filter(
      (b) => b.status === 'Заблокирован' || (b.expiry_date < todayStr && b.status !== 'Списан' && b.status !== 'Отгружен')
    );
  }, [batches]);

  const selectedForecasts = useMemo(() => {
    const pid = Number(selectedProductId);
    return forecasts
      .filter((f) => getFkId(f.product) === pid)
      .slice(0, Number(horizonDays));
  }, [forecasts, selectedProductId, horizonDays]);

  const chartData = useMemo(() => {
    return {
      labels: selectedForecasts.map((f) => f.target_date),
      datasets: [
        {
          label: 'Прогноз спроса (ед.)',
          data: selectedForecasts.map((f) => f.predicted_demand),
          borderColor: '#2563eb',
          backgroundColor: 'rgba(37, 99, 235, 0.15)',
          tension: 0.25,
          fill: false,
        },
      ],
    };
  }, [selectedForecasts]);

  if (!user) {
    return (
      <div className="login-wrapper">
        <form className="login-card" onSubmit={handleLogin}>
          <h1>Авторизация</h1>
          <p className="login-subtitle">Система прогнозирования потребности и управления запасами</p>
          {authError && <div className="alert alert-error">{authError}</div>}
          <div className="field">
            <label>Логин или электронная почта</label>
            <input
              className="input"
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              required
            />
          </div>
          <div className="field">
            <label>Пароль</label>
            <input
              className="input"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>
          <button className="btn btn-primary btn-full" type="submit">
            Войти
          </button>
        </form>
      </div>
    );
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <nav className="nav-tabs">
          {allowedTabs.map((tab) => (
            <button
              key={tab.id}
              type="button"
              className={`nav-btn ${activeTab === tab.id ? 'active' : ''}`}
              onClick={() => {
                setActiveTab(tab.id);
                setNotice({ type: '', text: '' });
              }}
            >
              {tab.label}
            </button>
          ))}
        </nav>
        <div className="user-panel">
          <span>
            {user.username} ({user.role})
          </span>
          <button type="button" className="btn" onClick={handleLogout}>
            Выход
          </button>
        </div>
      </header>

      {notice.text && <div className={`alert alert-${notice.type || 'info'}`}>{notice.text}</div>}

      {activeTab === 'stock' && (
        <section className="card">
          <h2>Складские остатки и статусы партий</h2>
          <div className="toolbar">
            <input
              className="input grow"
              type="text"
              placeholder="Поиск по товару или номеру партии"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
            <select
              className="select"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="Все">Все статусы</option>
              <option value="Принят">Принят</option>
              <option value="На хранении">На хранении</option>
              <option value="В комплектации">В комплектации</option>
              <option value="Отгружен">Отгружен</option>
              <option value="Заблокирован">Заблокирован</option>
              <option value="Списан">Списан</option>
            </select>
            <button type="button" className="btn" onClick={loadAllData} disabled={loading}>
              Обновить
            </button>
          </div>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Товар</th>
                  <th>Партия</th>
                  <th>Ячейка</th>
                  <th>Кол-во</th>
                  <th>Годен до</th>
                  <th>Статус</th>
                </tr>
              </thead>
              <tbody>
                {filteredBatches.map((b) => (
                  <tr key={b.id}>
                    <td>{productMap[getFkId(b.product)]?.name || `Товар #${getFkId(b.product)}`}</td>
                    <td>{b.batch_number}</td>
                    <td>{locationMap[getFkId(b.location)] || `#${getFkId(b.location)}`}</td>
                    <td>{b.quantity}</td>
                    <td>{b.expiry_date}</td>
                    <td>
                      <span className={getStatusBadgeClass(b.status)}>{b.status}</span>
                    </td>
                  </tr>
                ))}
                {filteredBatches.length === 0 && (
                  <tr>
                    <td colSpan="6">Партии не найдены.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {activeTab === 'receiving' && (
        <section className="card">
          <h2>Приемка и регистрация товарной партии</h2>
          <form onSubmit={handleCreateBatch}>
            <div className="form-grid">
              <div className="field">
                <label>Товар</label>
                <select
                  className="select"
                  value={newBatch.product}
                  onChange={(e) => setNewBatch({ ...newBatch, product: e.target.value })}
                  required
                >
                  {products.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name} ({p.sku})
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Поставщик</label>
                <select
                  className="select"
                  value={newBatch.supplier}
                  onChange={(e) => setNewBatch({ ...newBatch, supplier: e.target.value })}
                  required
                >
                  {suppliers.map((s) => (
                    <option key={s.id} value={s.id}>
                      {s.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Номер партии</label>
                <input
                  className="input"
                  type="text"
                  placeholder="Например, П-245"
                  value={newBatch.batch_number}
                  onChange={(e) => setNewBatch({ ...newBatch, batch_number: e.target.value })}
                  required
                />
              </div>
              <div className="field">
                <label>Ячейка хранения</label>
                <select
                  className="select"
                  value={newBatch.location}
                  onChange={(e) => setNewBatch({ ...newBatch, location: e.target.value })}
                  required
                >
                  {locations.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.zone} / {l.rack} / {l.cell}
                    </option>
                  ))}
                </select>
              </div>
              <div className="field">
                <label>Количество</label>
                <input
                  className="input"
                  type="number"
                  min="1"
                  value={newBatch.quantity}
                  onChange={(e) => setNewBatch({ ...newBatch, quantity: e.target.value })}
                  required
                />
              </div>
              <div className="field">
                <label>Дата изготовления</label>
                <input
                  className="input"
                  type="date"
                  value={newBatch.production_date}
                  onChange={(e) => setNewBatch({ ...newBatch, production_date: e.target.value })}
                  required
                />
              </div>
              <div className="field">
                <label>Срок годности до</label>
                <input
                  className="input"
                  type="date"
                  value={newBatch.expiry_date}
                  onChange={(e) => setNewBatch({ ...newBatch, expiry_date: e.target.value })}
                  required
                />
              </div>
            </div>
            <div className="actions-right">
              <button
                type="button"
                className="btn"
                onClick={() => setNewBatch((prev) => ({ ...prev, batch_number: '', quantity: '', expiry_date: '' }))}
              >
                Отмена
              </button>
              <button type="submit" className="btn btn-primary">
                Зарегистрировать
              </button>
            </div>
          </form>
        </section>
      )}

      {activeTab === 'picking' && (
        <section className="card">
          <h2>Комплектация и отгрузка заказов (принцип FEFO)</h2>
          <div className="toolbar">
            <button type="button" className="btn btn-primary" onClick={loadAllData}>
              Обновить список по FEFO
            </button>
          </div>
          {blockedBatches.length > 0 && (
            <div className="alert alert-warn">
              Внимание: просроченные партии ({blockedBatches.map((b) => b.batch_number).join(', ')}) автоматически
              заблокированы и исключены из листа комплектации.
            </div>
          )}
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Приоритет</th>
                  <th>Товар</th>
                  <th>Партия</th>
                  <th>Ячейка</th>
                  <th>Кол-во</th>
                  <th>Годен до</th>
                  <th>Статус</th>
                  <th>Действие</th>
                </tr>
              </thead>
              <tbody>
                {fefoBatches.map((b, idx) => (
                  <tr key={b.id}>
                    <td>{idx + 1}</td>
                    <td>{productMap[getFkId(b.product)]?.name || `Товар #${getFkId(b.product)}`}</td>
                    <td>{b.batch_number}</td>
                    <td>{locationMap[getFkId(b.location)] || `#${getFkId(b.location)}`}</td>
                    <td>{b.quantity}</td>
                    <td>{b.expiry_date}</td>
                    <td>
                      <span className={getStatusBadgeClass(b.status)}>{b.status}</span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={() => handleShipBatch(b.id)}
                      >
                        Подтвердить отгрузку
                      </button>
                    </td>
                  </tr>
                ))}
                {fefoBatches.length === 0 && (
                  <tr>
                    <td colSpan="8">Нет годных партий для отгрузки.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}

      {activeTab === 'writeoff' && (
        <section className="card">
          <h2>Оформление и подтверждение списания</h2>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Товар</th>
                  <th>Партия</th>
                  <th>Ячейка</th>
                  <th>Кол-во</th>
                  <th>Годен до</th>
                  <th>Статус</th>
                  <th>Действие</th>
                </tr>
              </thead>
              <tbody>
                {blockedBatches.map((b) => (
                  <tr key={b.id}>
                    <td>{productMap[getFkId(b.product)]?.name || `Товар #${getFkId(b.product)}`}</td>
                    <td>{b.batch_number}</td>
                    <td>{locationMap[getFkId(b.location)] || `#${getFkId(b.location)}`}</td>
                    <td>{b.quantity}</td>
                    <td>{b.expiry_date}</td>
                    <td>
                      <span className={getStatusBadgeClass(b.status)}>{b.status}</span>
                    </td>
                    <td>
                      <button
                        type="button"
                        className="btn btn-danger"
                        onClick={() => setConfirmWriteOff(b)}
                      >
                        Списать партию
                      </button>
                    </td>
                  </tr>
                ))}
                {blockedBatches.length === 0 && (
                  <tr>
                    <td colSpan="7">Заблокированных партий к списанию нет.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          <div className="field" style={{ marginTop: 16 }}>
            <label>Причина списания</label>
            <input
              className="input"
              type="text"
              value={writeOffReason}
              onChange={(e) => setWriteOffReason(e.target.value)}
            />
          </div>

          {confirmWriteOff && (
            <div className="confirm-bar">
              <span>
                Подтвердить списание партии {confirmWriteOff.batch_number} ({confirmWriteOff.quantity} ед.)?
              </span>
              <div className="actions-right">
                <button type="button" className="btn btn-danger" onClick={handleConfirmWriteOff}>
                  Подтвердить
                </button>
                <button type="button" className="btn" onClick={() => setConfirmWriteOff(null)}>
                  Отмена
                </button>
              </div>
            </div>
          )}
        </section>
      )}

      {activeTab === 'forecast' && (
        <section className="card">
          <h2>Прогноз спроса</h2>
          <div className="toolbar">
            <select
              className="select"
              value={selectedProductId}
              onChange={(e) => setSelectedProductId(e.target.value)}
            >
              {products.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
            <select
              className="select"
              value={horizonDays}
              onChange={(e) => setHorizonDays(Number(e.target.value))}
            >
              <option value={7}>7 дней</option>
              <option value={14}>14 дней</option>
              <option value={30}>30 дней</option>
            </select>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleRunForecast}
              disabled={mlBusy}
            >
              {mlBusy ? 'Расчет...' : 'Пересчитать прогноз (ML)'}
            </button>
          </div>

          {selectedForecasts.length > 0 ? (
            <>
              <div className="chart-box">
                <Line
                  data={chartData}
                  options={{
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                      legend: { position: 'top' },
                    },
                    scales: {
                      y: { beginAtZero: true },
                    },
                  }}
                />
              </div>
              <div className="table-wrap">
                <table className="table">
                  <thead>
                    <tr>
                      <th>Целевая дата</th>
                      <th>Прогноз спроса (ед.)</th>
                      <th>Версия модели</th>
                    </tr>
                  </thead>
                  <tbody>
                    {selectedForecasts.map((f) => (
                      <tr key={f.id}>
                        <td>{f.target_date}</td>
                        <td>{f.predicted_demand}</td>
                        <td>{f.model_version}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </>
          ) : (
            <div className="alert alert-info">
              Прогноз для выбранного товара еще не рассчитан. Нажмите «Пересчитать прогноз (ML)».
            </div>
          )}
        </section>
      )}

      {activeTab === 'plan' && (
        <section className="card">
          <h2>Формирование и согласование плана закупок</h2>
          <div className="toolbar">
            <label className="file-label">
              Загрузить историю продаж (CSV)
              <input type="file" accept=".csv" onChange={handleUploadCsv} />
            </label>
            <button
              type="button"
              className="btn btn-primary"
              onClick={handleRunForecast}
              disabled={mlBusy}
            >
              {mlBusy ? 'Расчет...' : 'Рассчитать прогноз и план'}
            </button>
          </div>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>Товар</th>
                  <th>Рекомендуемый объем (ед.)</th>
                  <th>Дата заказа</th>
                  <th>Статус</th>
                  <th>Действие</th>
                </tr>
              </thead>
              <tbody>
                {recommendations.map((rec) => (
                  <tr key={rec.id}>
                    <td>{productMap[getFkId(rec.product)]?.name || `Товар #${getFkId(rec.product)}`}</td>
                    <td>{rec.recommended_qty}</td>
                    <td>{rec.order_date}</td>
                    <td>
                      <span className={rec.is_approved ? 'badge badge-ok' : 'badge badge-warn'}>
                        {rec.is_approved ? 'Согласовано' : 'На согласовании'}
                      </span>
                    </td>
                    <td>
                      {!rec.is_approved ? (
                        <button
                          type="button"
                          className="btn btn-success"
                          onClick={() => handleApproveRec(rec.id)}
                        >
                          Согласовать
                        </button>
                      ) : (
                        'Утверждено'
                      )}
                    </td>
                  </tr>
                ))}
                {recommendations.length === 0 && (
                  <tr>
                    <td colSpan="5">Рекомендации по закупкам отсутствуют. Нажмите «Рассчитать прогноз и план».</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>
      )}
    </div>
  );
}