
import { useEffect, useState } from 'react'
import './App.css'
import './Auth.css'


const API_URL = (
  import.meta.env.VITE_API_URL ||
  'https://ai-fitness-nutrition-tracker-production.up.railway.app'
).replace(/\/$/, '')


const AUTH_KEY = 'fitnourish-token'

const menuItems = [
  { icon: '▦', label: 'Dashboard' },
  { icon: '👤', label: 'My Profile' },
  { icon: '📷', label: 'Food Recognition' },
  { icon: '🥗', label: 'Nutrition Tracker' },
  { icon: '🏋️', label: 'Workout Plan' },
  { icon: '📈', label: 'Progress' },
]

const emptyDaily = {
  calories: 0,
  protein: 0,
  carbohydrates: 0,
  fat: 0,
  quantity_grams: 0,
  meal_count: 0,
}

const emptyProfile = {
  name: '',
  age: '',
  height: '',
  weight: '',
  goal: 'Weight Loss',
}

// Turns "2026-10-12" into "12 Oct 2026" without timezone surprises.
function formatAppDate(dateKey) {
  if (!dateKey) return ''
  const [y, m, d] = String(dateKey).slice(0, 10).split('-').map(Number)
  if (!y || !m || !d) return String(dateKey)

  return new Date(y, m - 1, d).toLocaleDateString('en-IN', {
    day: 'numeric',
    month: 'short',
    year: 'numeric',
  })
}

// Builds the chart rows ending on the APP date (from the backend),
// not on the real computer date.
function buildHistoryRows(historyRecords, days, endDateKey) {
  const records = new Map(
    (historyRecords || []).map((item) => [
      String(item.date).slice(0, 10),
      item,
    ])
  )

  let endYear
  let endMonth
  let endDay

  if (endDateKey) {
    ;[endYear, endMonth, endDay] = String(endDateKey)
      .slice(0, 10)
      .split('-')
      .map(Number)
    endMonth -= 1
  } else {
    const now = new Date()
    endYear = now.getFullYear()
    endMonth = now.getMonth()
    endDay = now.getDate()
  }

  const rows = []

  for (let offset = days - 1; offset >= 0; offset -= 1) {
    const day = new Date(endYear, endMonth, endDay - offset)

    const dateKey = [
      day.getFullYear(),
      String(day.getMonth() + 1).padStart(2, '0'),
      String(day.getDate()).padStart(2, '0'),
    ].join('-')

    const record = records.get(dateKey)

    rows.push({
      date: dateKey,
      label: day.toLocaleDateString('en-IN', {
        day: 'numeric',
        month: 'short',
      }),
      calories: Number(record?.calories || 0),
      protein: Number(record?.protein || 0),
      meal_count: Number(record?.meal_count || 0),
    })
  }

  return rows
}

function App() {
  const [activeMenu, setActiveMenu] = useState('Dashboard')

  const [profile, setProfile] = useState({ ...emptyProfile })

  const [token, setToken] = useState(
    () => sessionStorage.getItem(AUTH_KEY) || ''
  )

  const [user, setUser] = useState(null)
  const [authChecking, setAuthChecking] = useState(true)
  const [authMode, setAuthMode] = useState('login')
  const [authBusy, setAuthBusy] = useState(false)
  const [authError, setAuthError] = useState('')

  const [authForm, setAuthForm] = useState({
    name: '',
    email: '',
    password: '',
  })

  async function apiFetch(url, options = {}) {
    const headers = new Headers(options.headers || {})

    if (token) {
      headers.set('Authorization', `Bearer ${token}`)
    }

    return fetch(url, { ...options, headers })
  }

  function logout() {
    sessionStorage.removeItem(AUTH_KEY)
    setToken('')
    setUser(null)
    setProfile({ ...emptyProfile })
    setDaily({ ...emptyDaily })
    setMeals([])
    setHistory([])
    setAppDate('')
    setResult(null)
    setNutrition(null)
    setSelectedFile(null)
    setPreview('')
    setActiveMenu('Dashboard')
  }

  async function submitAuth(event) {
    event.preventDefault()
    setAuthError('')
    setAuthBusy(true)

    try {
      const registering = authMode === 'register'

      const payload = registering
        ? authForm
        : {
            email: authForm.email,
            password: authForm.password,
          }

      const response = await fetch(
        `${API_URL}/auth/${registering ? 'register' : 'login'}`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          typeof data.detail === 'string'
            ? data.detail
            : 'Authentication failed.'
        )
      }

      if (registering) {
        setAuthMode('login')
        setAuthForm(previous => ({
          ...previous,
          password: '',
        }))
        setAuthError('Account created. Please log in.')
      } else {
        sessionStorage.setItem(AUTH_KEY, data.access_token)
        setToken(data.access_token)
        setUser(data.user)
        setProfile({ ...emptyProfile })
      }
    } catch (err) {
      setAuthError(err.message || 'Connection failed.')
    } finally {
      setAuthBusy(false)
    }
  }

  useEffect(() => {
    let active = true

    if (!token) {
      setAuthChecking(false)
      return
    }

    setAuthChecking(true)

    fetch(`${API_URL}/auth/me`, {
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })
      .then(async response => {
        if (!response.ok) {
          throw new Error('Session expired')
        }
        return response.json()
      })
      .then(data => {
        if (active) setUser(data)
      })
      .catch(() => {
        if (active) logout()
      })
      .finally(() => {
        if (active) setAuthChecking(false)
      })

    return () => {
      active = false
    }
  }, [token])

  const [profileMessage, setProfileMessage] = useState('')
  const [selectedFile, setSelectedFile] = useState(null)
  const [preview, setPreview] = useState('')
  const [result, setResult] = useState(null)
  const [nutrition, setNutrition] = useState(null)
  const [grams, setGrams] = useState(100)
  const [mealType, setMealType] = useState('Lunch')

  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [apiStatus, setApiStatus] = useState('Checking...')

  const [daily, setDaily] = useState(emptyDaily)
  const [meals, setMeals] = useState([])

  // The date the app is currently working with (controlled by the backend).
  const [appDate, setAppDate] = useState('')
  const [isSimulated, setIsSimulated] = useState(false)
  const [refreshMessage, setRefreshMessage] = useState('')

  const [history, setHistory] = useState([])
  const [historyDays, setHistoryDays] = useState(7)
  const [historyLoading, setHistoryLoading] = useState(false)
  const [refreshing, setRefreshing] = useState(false)
  const [historyError, setHistoryError] = useState('')



  // Load backend status, app date, today's meals and history on startup.
  useEffect(() => {
    if (!user || !token) return

    async function initialLoad() {
      try {
        const response = await apiFetch(
          `${API_URL}/auth/profile`
        )

        if (response.ok) {
          const saved = await response.json()

          setProfile({
            ...emptyProfile,
            ...Object.fromEntries(
              Object.entries(saved).map(([key, value]) => [
                key,
                value ?? '',
              ])
            ),
            goal: saved.goal || 'Weight Loss',
          })
        }
      } catch (err) {
        console.error('Profile loading failed:', err)
      }

      try {
        const response = await apiFetch(`${API_URL}/health`)
        const data = await response.json()
        setApiStatus(
          data.model_loaded ? 'AI model online' : 'Model not loaded'
        )
      } catch {
        setApiStatus('Backend offline')
      }

      try {
        const response = await apiFetch(`${API_URL}/app-date`)
        const data = await response.json()

        if (response.ok) {
          setAppDate(data.date)
          setIsSimulated(Boolean(data.is_simulated))
        }
      } catch (err) {
        console.error('Could not load app date:', err)
      }

      await loadDailyMeals()
      await loadDailyHistory(historyDays)
    }

    initialLoad()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user?.id, token])

  // Automatically refresh daily data when a new REAL day starts.
  useEffect(() => {
    if (!user || !token) return

    let timerId
    let lastDate = new Date().toDateString()

    async function refreshForNewDay() {
      const currentDate = new Date().toDateString()

      if (currentDate !== lastDate) {
        lastDate = currentDate

        await Promise.all([
          loadDailyMeals(),
          loadDailyHistory(historyDays),
        ])
      }
    }

    function scheduleNextMidnight() {
      const now = new Date()

      const nextMidnight = new Date(
        now.getFullYear(),
        now.getMonth(),
        now.getDate() + 1,
        0,
        0,
        1
      )

      timerId = setTimeout(async () => {
        await refreshForNewDay()
        scheduleNextMidnight()
      }, nextMidnight.getTime() - now.getTime())
    }

    function handleVisibilityChange() {
      if (!document.hidden) {
        refreshForNewDay()
      }
    }

    scheduleNextMidnight()

    document.addEventListener(
      'visibilitychange',
      handleVisibilityChange
    )

    return () => {
      clearTimeout(timerId)
      document.removeEventListener(
        'visibilitychange',
        handleVisibilityChange
      )
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [historyDays, user?.id, token])

  useEffect(() => {
    return () => {
      if (preview) {
        URL.revokeObjectURL(preview)
      }
    }
  }, [preview])

  async function loadDailyMeals({ throwOnError = false } = {}) {
    try {
      const response = await apiFetch(`${API_URL}/meals/today`)
      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Could not load today’s meals.'
        )
      }

      setDaily({
        ...emptyDaily,
        ...(data.totals || {}),
      })

      setMeals(data.meals || [])

      if (data.date) {
        setAppDate(data.date)
      }

      return true
    } catch (err) {
      console.error('Daily meal loading failed:', err)

      if (throwOnError) {
        throw err
      }

      setHistoryError(
        err.message || 'Could not refresh today’s meals.'
      )

      return false
    }
  }

  function updateProfile(event) {
    const { name, value } = event.target

    setProfile((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  async function saveProfile(event) {
    event.preventDefault()
    setProfileMessage('Saving profile...')

    try {
      const height = Number(profile.height)
      const weight = Number(profile.weight)

      const bmi =
        height > 0 && weight > 0
          ? weight / (height / 100) ** 2
          : null

      const response = await apiFetch(
        `${API_URL}/auth/profile`,
        {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            name: profile.name,
            age: profile.age === ''
              ? null
              : Number(profile.age),
            height: profile.height === ''
              ? null
              : height,
            weight: profile.weight === ''
              ? null
              : weight,
            goal: profile.goal,
            bmi,
          }),
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Profile saving failed.'
        )
      }

      setProfileMessage('Profile saved to MySQL!')
      setUser(previous =>
        previous
          ? { ...previous, name: profile.name }
          : previous
      )
    } catch (err) {
      setProfileMessage(
        err.message || 'Profile saving failed.'
      )
    }
  }

  function handleImageChange(event) {
    const file = event.target.files?.[0]

    if (!file) return

    if (
      !['image/jpeg', 'image/png', 'image/webp'].includes(file.type)
    ) {
      setError('Please choose a JPG, PNG, or WEBP image.')
      return
    }

    if (preview) {
      URL.revokeObjectURL(preview)
    }

    setSelectedFile(file)
    setPreview(URL.createObjectURL(file))
    setResult(null)
    setNutrition(null)
    setError('')
    setSuccess('')
  }

  async function analyseFood() {
    if (!selectedFile) {
      setError('First, choose a food image.')
      return
    }

    setLoading(true)
    setError('')
    setSuccess('')
    setResult(null)
    setNutrition(null)

    try {
      const formData = new FormData()
      formData.append('file', selectedFile)

      const response = await apiFetch(`${API_URL}/predict`, {
        method: 'POST',
        body: formData,
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Food prediction failed.')
      }

      setResult(data)

      const nutritionResponse = await fetch(
        `${API_URL}/nutrition/${encodeURIComponent(data.predicted_food)}`
      )

      const nutritionData = await nutritionResponse.json()

      if (!nutritionResponse.ok) {
        setNutrition(null)

        throw new Error(
          nutritionData.detail ||
            'Nutrition data was not found for this food.'
        )
      }

      setNutrition(nutritionData)
      setGrams(nutritionData.reference_grams || 100)
    } catch (err) {
      setError(
        err.message ||
          'Cannot connect to backend. Check whether FastAPI is running.'
      )
    } finally {
      setLoading(false)
    }
  }

  const referenceGrams = Number(nutrition?.reference_grams) || 100
  const validGrams = Math.max(0, Number(grams) || 0)
  const multiplier = validGrams / referenceGrams

  const calories = nutrition
    ? Number(nutrition.calories) * multiplier
    : 0

  const protein = nutrition
    ? Number(nutrition.protein) * multiplier
    : 0

  const carbs = nutrition
    ? Number(nutrition.carbohydrates) * multiplier
    : 0

  const fat = nutrition
    ? Number(nutrition.fat) * multiplier
    : 0

  function prettyFood(name) {
    return String(name || '')
      .replaceAll('_', ' ')
      .replace(/\b\w/g, (letter) => letter.toUpperCase())
  }

  async function saveMeal() {
    if (!result || !nutrition) {
      setError('Analyse food with available nutrition data first.')
      return
    }

    if (!validGrams || validGrams > 5000) {
      setError('Quantity must be between 1 and 5000 grams.')
      return
    }

    setSaving(true)
    setError('')
    setSuccess('')

    try {
      const response = await apiFetch(`${API_URL}/meals`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          food_name: result.predicted_food,
          meal_type: mealType,
          quantity_grams: validGrams,
          calories: Number(calories.toFixed(2)),
          protein: Number(protein.toFixed(2)),
          carbohydrates: Number(carbs.toFixed(2)),
          fat: Number(fat.toFixed(2)),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not save meal.')
      }

      setSuccess(
        `Saved ${prettyFood(result.predicted_food)} for ${formatAppDate(
          data.meal_date
        )}!`
      )

      // A meal can be saved successfully even if the reload fails.
      await loadDailyMeals()
    } catch (err) {
      setError(
        err.message || 'Meal save failed. Check MySQL and the backend.'
      )
    } finally {
      setSaving(false)
    }
  }

  // History loading reports errors and uses the APP date as the last day.
  async function loadDailyHistory(
    days = historyDays,
    { throwOnError = false } = {}
  ) {
    setHistoryLoading(true)
    setHistoryError('')

    try {
      const response = await fetch(
        `${API_URL}/meals/history?days=${days}`
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Could not load meal history.'
        )
      }

      setHistory(buildHistoryRows(data.history, days, data.end_date))
      return true
    } catch (err) {
      console.error('Daily history loading failed:', err)

      setHistoryError(
        err.message || 'Unable to load daily history.'
      )

      if (throwOnError) {
        throw err
      }

      return false
    } finally {
      setHistoryLoading(false)
    }
  }

  // REFRESH BUTTON:
  // 1. Moves the app date to the NEXT day (saved by the backend).
  // 2. Reloads today's meals -> the new day has no meals, so every
  //    nutrition value starts from zero.
  // 3. Reloads the history chart ending on the new date.
  async function refreshProgress() {
    if (refreshing) return

    setRefreshing(true)
    setHistoryError('')
    setRefreshMessage('')

    try {
      const nextResponse = await apiFetch(`${API_URL}/app-date/next`, {
        method: 'POST',
      })
      const nextData = await nextResponse.json()

      if (!nextResponse.ok) {
        throw new Error(
          nextData.detail || 'Could not move to the next day.'
        )
      }

      setAppDate(nextData.date)
      setIsSimulated(Boolean(nextData.is_simulated))

      const [todayResponse, historyResponse] = await Promise.all([
        apiFetch(`${API_URL}/meals/today`),
        apiFetch(`${API_URL}/meals/history?days=${historyDays}`),
      ])

      const todayData = await todayResponse.json()
      const historyData = await historyResponse.json()

      if (!todayResponse.ok) {
        throw new Error(
          todayData.detail || 'Could not refresh today meals.'
        )
      }

      if (!historyResponse.ok) {
        throw new Error(
          historyData.detail || 'Could not refresh meal history.'
        )
      }

      setDaily({ ...emptyDaily, ...todayData.totals })
      setMeals(todayData.meals || [])
      setHistory(
        buildHistoryRows(
          historyData.history,
          historyDays,
          historyData.end_date
        )
      )

      setRefreshMessage(
        `Moved to ${formatAppDate(nextData.date)}. Nutrition values start from zero.`
      )
    } catch (err) {
      console.error('Refresh failed:', err)
      setHistoryError(
        err.message || 'Refresh failed. Please try again.'
      )
    } finally {
      setRefreshing(false)
    }
  }

  // Optional: jump back to the real current date.
  async function resetToRealDate() {
    if (refreshing) return

    setRefreshing(true)
    setHistoryError('')
    setRefreshMessage('')

    try {
      const response = await apiFetch(`${API_URL}/app-date/reset`, {
        method: 'POST',
      })
      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Could not reset the date.')
      }

      setAppDate(data.date)
      setIsSimulated(Boolean(data.is_simulated))

      await loadDailyMeals()
      await loadDailyHistory(historyDays)

      setRefreshMessage(
        `Back to the real date: ${formatAppDate(data.date)}.`
      )
    } catch (err) {
      setHistoryError(err.message || 'Could not reset the date.')
    } finally {
      setRefreshing(false)
    }
  }

  function renderRefreshStatus() {
    return (
      <>
        {historyError && (
          <p className="error-message" role="alert">
            {historyError}
          </p>
        )}

        {refreshMessage && (
          <p className="success-message" role="status">
            {refreshMessage}
          </p>
        )}
      </>
    )
  }

  function renderMealTable() {
    if (meals.length === 0) {
      return (
        <p className="helper-text">
          No meals saved for this day yet.
        </p>
      )
    }

    return (
      <div className="meal-table-wrap">
        <table className="meal-table">
          <thead>
            <tr>
              <th>Food</th>
              <th>Meal</th>
              <th>Quantity</th>
              <th>Calories</th>
              <th>Protein</th>
              <th>Time</th>
            </tr>
          </thead>

          <tbody>
            {meals.map((meal, index) => (
              <tr key={meal.id ?? `${meal.food_name}-${index}`}>
                <td>{prettyFood(meal.food_name)}</td>
                <td>{meal.meal_type}</td>
                <td>{meal.quantity_grams} g</td>
                <td>{meal.calories} kcal</td>
                <td>{meal.protein} g</td>
                <td>{meal.time || '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    )
  }

  function renderFoodRecognition() {
    return (
      <section className="workspace-grid">
        <article className="panel upload-panel">
          <div className="panel-heading">
            <div>
              <h2>AI Food Recognition</h2>
              <p>Upload a food image for prediction</p>
            </div>
            <span className="panel-symbol">✧</span>
          </div>

          <label className="upload-area">
            {preview ? (
              <img
                src={preview}
                alt="Selected food"
                className="food-preview"
              />
            ) : (
              <>
                <div className="upload-icon">↑</div>
                <strong>Choose a food image</strong>
                <span>PNG, JPG or WEBP</span>
              </>
            )}

            <input
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={handleImageChange}
            />
          </label>

          <button
            type="button"
            className="primary-button full-button"
            onClick={analyseFood}
            disabled={!selectedFile || loading}
          >
            {loading ? 'Analysing image...' : 'Analyse Image →'}
          </button>

          {error && (
            <p className="error-message" role="alert">
              {error}
            </p>
          )}

          {success && (
            <p className="success-message" role="status">
              {success}
            </p>
          )}

          {result && (
            <div className="prediction-results">
              <h3>{prettyFood(result.predicted_food)}</h3>

              <p>
                Confidence: <strong>{result.confidence}%</strong>
              </p>

              <h4>Top 3 Predictions</h4>

              {result.top_predictions?.map((item, index) => (
                <div
                  key={`${item.food}-${index}`}
                  className="prediction-item"
                >
                  <div className="prediction-label">
                    <span>
                      {index + 1}. {prettyFood(item.food)}
                    </span>
                    <strong>{item.confidence}%</strong>
                  </div>

                  <progress value={item.confidence} max="100" />
                </div>
              ))}

              <p className="helper-text">
                Powered by AE-MobileNetV2 + CBAM.
              </p>
            </div>
          )}
        </article>

        <article className="panel nutrition-panel">
          <div className="panel-heading">
            <div>
              <h2>Nutrition Summary</h2>
              <p>Nutrition values for the selected food</p>
            </div>
            <span className="panel-symbol green-symbol">♡</span>
          </div>

          {!result && (
            <div className="empty-state">
              <div className="empty-plate">🥗</div>
              <strong>No food analysed yet</strong>
              <p>Upload and analyse a food image.</p>
            </div>
          )}

          {result && !nutrition && (
            <div className="empty-state">
              <div className="empty-plate">🥗</div>
              <strong>{prettyFood(result.predicted_food)}</strong>
              <p>Nutrition information is unavailable.</p>
            </div>
          )}

          {nutrition && (
            <>
              <div className="empty-state">
                <div className="empty-plate">🥗</div>
                <strong>{prettyFood(result.predicted_food)}</strong>
                <p>Reference serving: {referenceGrams} g</p>
              </div>

              <label htmlFor="food-grams">Quantity (grams)</label>

              <input
                id="food-grams"
                type="number"
                min="1"
                max="5000"
                value={grams}
                onChange={(event) =>
                  setGrams(
                    event.target.value === ''
                      ? ''
                      : Number(event.target.value)
                  )
                }
              />

              <label htmlFor="meal-type">Meal type</label>

              <select
                id="meal-type"
                value={mealType}
                onChange={(event) => setMealType(event.target.value)}
              >
                <option>Breakfast</option>
                <option>Lunch</option>
                <option>Dinner</option>
                <option>Snack</option>
              </select>

              <div className="macro-grid">
                <div>
                  <span>Calories</span>
                  <strong>{calories.toFixed(0)} kcal</strong>
                </div>
                <div>
                  <span>Protein</span>
                  <strong>{protein.toFixed(1)} g</strong>
                </div>
                <div>
                  <span>Carbs</span>
                  <strong>{carbs.toFixed(1)} g</strong>
                </div>
                <div>
                  <span>Fat</span>
                  <strong>{fat.toFixed(1)} g</strong>
                </div>
              </div>

              <button
                type="button"
                className="primary-button full-button"
                onClick={saveMeal}
                disabled={saving || !validGrams || validGrams > 5000}
              >
                {saving ? 'Saving meal...' : 'Save Meal ✓'}
              </button>
            </>
          )}
        </article>
      </section>
    )
  }

  function renderDashboard() {
    return (
      <>
        <section className="welcome-banner">
          <div>
            <span className="banner-label">YOUR HEALTH, YOUR WAY</span>
            <h2>
              Build healthier habits.
              <br />
              One day at a time.
            </h2>
            <p>Your personal fitness and nutrition companion.</p>

            <button
              type="button"
              className="primary-button"
              onClick={() => setActiveMenu('Food Recognition')}
            >
              Analyse Your Food →
            </button>
          </div>

          <div className="banner-art" aria-hidden="true">
            <div className="art-circle">✦</div>
            <div className="art-ring ring-one" />
            <div className="art-ring ring-two" />
            <div className="art-leaf">❋</div>
            <div className="art-caption">
              NOURISH
              <br />
              YOURSELF
            </div>
          </div>
        </section>

        <div className="section-heading">
          <div>
            <h2>Today's Overview</h2>
            <p>
              {daily.meal_count} meal(s) saved on{' '}
              {formatAppDate(appDate) || 'today'}
            </p>
          </div>
          <span className="date-label">
            {appDate ? formatAppDate(appDate).toUpperCase() : 'DAILY TRACKER'}
          </span>
        </div>

        {renderRefreshStatus()}

        <section className="stats-grid">
          <article className="stat-card">
            <div className="stat-top">
              <span>Daily Calories</span>
              <span className="stat-icon peach">⚡</span>
            </div>
            <h3>
              {Number(daily.calories).toFixed(0)} <small>kcal</small>
            </h3>
            <div className="progress-track">
              <div
                style={{
                  width: `${Math.min((Number(daily.calories) / 2000) * 100, 100)}%`,
                }}
              />
            </div>
            <p>Saved meals for this day</p>
          </article>

          <article className="stat-card">
            <div className="stat-top">
              <span>Protein</span>
              <span className="stat-icon mint">✦</span>
            </div>
            <h3>
              {Number(daily.protein).toFixed(1)} <small>g</small>
            </h3>
            <div className="progress-track mint-track">
              <div
                style={{
                  width: `${Math.min(Number(daily.protein), 100)}%`,
                }}
              />
            </div>
            <p>Total protein for this day</p>
          </article>

          <article className="stat-card">
            <div className="stat-top">
              <span>Food Quantity</span>
              <span className="stat-icon blue">⚖️</span>
            </div>
            <h3>
              {Number(daily.quantity_grams).toFixed(0)} <small>g</small>
            </h3>
            <div className="progress-track blue-track">
              <div
                style={{
                  width: `${Math.min(Number(daily.quantity_grams) / 10, 100)}%`,
                }}
              />
            </div>
            <p>Total quantity logged</p>
          </article>
        </section>

        <section className="panel progress-meals-panel">
          <div className="panel-heading">
            <div>
              <h2>Today's Saved Meals</h2>
              <p>Records retrieved from MySQL</p>
            </div>

            <button
              type="button"
              className="primary-button"
              onClick={refreshProgress}
              disabled={refreshing}
            >
              {refreshing ? 'Refreshing...' : 'Refresh ↻'}
            </button>
          </div>

          {renderMealTable()}
        </section>
      </>
    )
  }

  function renderProfile() {
    const height = Number(profile.height)
    const weight = Number(profile.weight)

    const bmi =
      height > 0 && weight > 0
        ? weight / (height / 100) ** 2
        : null

    return (
      <section className="panel page-panel">
        <div className="panel-heading">
          <div>
            <h2>My Fitness Profile</h2>
            <p>Personal details and fitness goal</p>
          </div>
          <span className="panel-symbol">👤</span>
        </div>

        <form onSubmit={saveProfile} className="profile-form">
          <label htmlFor="profile-name">Full name</label>
          <input
            id="profile-name"
            name="name"
            value={profile.name}
            onChange={updateProfile}
            placeholder="Enter your name"
            required
          />

          <label htmlFor="profile-age">Age</label>
          <input
            id="profile-age"
            name="age"
            type="number"
            min="1"
            max="120"
            value={profile.age}
            onChange={updateProfile}
            required
          />

          <label htmlFor="profile-height">Height (cm)</label>
          <input
            id="profile-height"
            name="height"
            type="number"
            min="1"
            max="300"
            value={profile.height}
            onChange={updateProfile}
            required
          />

          <label htmlFor="profile-weight">Weight (kg)</label>
          <input
            id="profile-weight"
            name="weight"
            type="number"
            min="1"
            max="500"
            step="0.1"
            value={profile.weight}
            onChange={updateProfile}
            required
          />

          <label htmlFor="profile-goal">Fitness goal</label>
          <select
            id="profile-goal"
            name="goal"
            value={profile.goal}
            onChange={updateProfile}
          >
            <option>Weight Loss</option>
            <option>Muscle Gain</option>
            <option>Maintain Weight</option>
            <option>Improve Fitness</option>
          </select>

          <button className="primary-button full-button" type="submit">
            Save Profile ✓
          </button>
        </form>

        {profileMessage && (
          <p className="success-message" role="status">
            {profileMessage}
          </p>
        )}

        {bmi && (
          <div className="profile-bmi">
            <span>Your BMI estimate</span>
            <strong>{bmi.toFixed(1)}</strong>
            <small>BMI is a screening measure, not a diagnosis.</small>
          </div>
        )}

        <p className="helper-text">
          Profile details are saved to your personal MySQL account.
        </p>
      </section>
    )
  }

  function renderWorkout() {
    const workouts = [
      ['Monday', 'Full-body strength', '20–30 min', 'Squats, wall push-ups and light core work'],
      ['Tuesday', 'Cardio', '20–30 min', 'Brisk walking or cycling'],
      ['Wednesday', 'Strength and mobility', '20–30 min', 'Comfortable strength exercises and stretching'],
      ['Thursday', 'Active recovery', '15–20 min', 'Easy walking and mobility'],
      ['Friday', 'Full-body strength', '20–30 min', 'Repeat comfortable strength exercises'],
      ['Saturday', 'Fun activity', '30 min', 'Sports, dancing or cycling'],
      ['Sunday', 'Rest and recovery', 'Rest day', 'Relax and recover'],
    ]

    return (
      <section className="panel page-panel">
        <div className="panel-heading">
          <div>
            <h2>Your Weekly Workout Plan</h2>
            <p>Goal: {profile.goal}</p>
          </div>
          <span className="panel-symbol">🏋️</span>
        </div>

        <div className="workout-list">
          {workouts.map(([day, title, duration, details]) => (
            <article className="workout-item" key={day}>
              <div className="workout-day">{day.slice(0, 3)}</div>
              <div className="workout-info">
                <strong>{day} · {title}</strong>
                <span>{details}</span>
              </div>
              <small>{duration}</small>
            </article>
          ))}
        </div>

        <p className="helper-text">
          This is a sample beginner plan. Adjust it to your abilities
          and rest whenever needed.
        </p>
      </section>
    )
  }

  function renderProgress() {
    const maxCalories = Math.max(
      2000,
      ...history.map((day) => day.calories)
    )

    return (
      <section className="page-panel">
        <div className="section-heading">
          <div>
            <h2>Your Progress</h2>
            <p>
              Daily nutrition history from MySQL
              {appDate ? ` · Current day: ${formatAppDate(appDate)}` : ''}
            </p>
          </div>

          <div>
            <button
              type="button"
              className="primary-button"
              onClick={refreshProgress}
              disabled={refreshing || historyLoading}
            >
              {refreshing ? 'Refreshing...' : 'Refresh ↻'}
            </button>

            {isSimulated && (
              <button
                type="button"
                className="primary-button"
                onClick={resetToRealDate}
                disabled={refreshing || historyLoading}
                style={{ marginLeft: '8px' }}
              >
                Back to real date
              </button>
            )}
          </div>
        </div>

        {renderRefreshStatus()}

        {success && (
          <p className="success-message" role="status">
            {success}
          </p>
        )}

        <section className="stats-grid">
          <article className="stat-card">
            <div className="stat-top">
              <span>Today's Calories</span>
            </div>
            <h3>
              {Number(daily.calories).toFixed(0)} <small>kcal</small>
            </h3>
            <p>Saved meals for this day</p>
          </article>

          <article className="stat-card">
            <div className="stat-top">
              <span>Today's Protein</span>
            </div>
            <h3>
              {Number(daily.protein).toFixed(1)} <small>g</small>
            </h3>
            <p>Total protein for this day</p>
          </article>

          <article className="stat-card">
            <div className="stat-top">
              <span>Meals logged</span>
            </div>
            <h3>{Number(daily.meal_count) || 0}</h3>
            <p>Meals saved on this day</p>
          </article>
        </section>

        <section className="panel history-chart-panel">
          <div className="panel-heading">
            <div>
              <h2>Daily Calorie Trend</h2>
              <p>Compare calories logged each day</p>
            </div>
          </div>

          <label htmlFor="history-days">Time period</label>

          <select
            id="history-days"
            value={historyDays}
            onChange={(event) => {
              const days = Number(event.target.value)
              setHistoryDays(days)
              loadDailyHistory(days)
            }}
          >
            <option value={7}>Last 7 days</option>
            <option value={14}>Last 14 days</option>
            <option value={30}>Last 30 days</option>
          </select>

          {historyLoading && (
            <p className="helper-text">
              Loading daily history...
            </p>
          )}

          {!historyLoading && history.length > 0 && (
            <div
              className="calorie-chart"
              role="img"
              aria-label={`Daily calorie intake for the last ${historyDays} days`}
            >
              {history.map((day) => {
                const barHeight =
                  day.calories > 0
                    ? Math.max(
                        4,
                        (day.calories / maxCalories) * 180
                      )
                    : 0

                return (
                  <div
                    className="chart-column"
                    key={day.date}
                    title={`${day.date}: ${Math.round(day.calories)} kcal`}
                  >
                    <span className="chart-value">
                      {day.calories > 0
                        ? Math.round(day.calories)
                        : '—'}
                    </span>

                    <div className="chart-bar-area">
                      <div
                        className="chart-bar"
                        style={{ height: `${barHeight}px` }}
                      />
                    </div>

                    <span className="chart-date">{day.label}</span>
                  </div>
                )
              })}
            </div>
          )}

          <p className="helper-text">
            Only meals saved in MySQL are counted. Days without saved
            meals show zero.
          </p>
        </section>

        <section className="panel progress-meals-panel">
          <div className="panel-heading">
            <div>
              <h2>Today's Meal History</h2>
              <p>Existing MySQL meal records</p>
            </div>
          </div>

          {renderMealTable()}
        </section>
      </section>
    )
  }

  function renderNutritionTracker() {
    return (
      <>
        {renderRefreshStatus()}

        <section className="stats-grid">
          <article className="stat-card">
            <span>Calories</span>
            <h3>
              {Number(daily.calories).toFixed(0)} <small>kcal</small>
            </h3>
          </article>

          <article className="stat-card">
            <span>Protein</span>
            <h3>
              {Number(daily.protein).toFixed(1)} <small>g</small>
            </h3>
          </article>

          <article className="stat-card">
            <span>Carbohydrates</span>
            <h3>
              {Number(daily.carbohydrates).toFixed(1)} <small>g</small>
            </h3>
          </article>
        </section>

        <section className="panel progress-meals-panel">
          <div className="panel-heading">
            <div>
              <h2>Today's Nutrition Tracker</h2>
              <p>
                Saved meals for{' '}
                {formatAppDate(appDate) || 'today'}
              </p>
            </div>

            <button
              type="button"
              className="primary-button"
              onClick={refreshProgress}
              disabled={refreshing}
            >
              {refreshing ? 'Refreshing...' : 'Refresh ↻'}
            </button>
          </div>

          {renderMealTable()}

          <button
            type="button"
            className="primary-button full-button"
            onClick={() => setActiveMenu('Food Recognition')}
          >
            Analyse New Food →
          </button>
        </section>
      </>
    )
  }

  function renderPage() {
    switch (activeMenu) {
      case 'Dashboard':
        return renderDashboard()
      case 'My Profile':
        return renderProfile()
      case 'Food Recognition':
        return renderFoodRecognition()
      case 'Nutrition Tracker':
        return renderNutritionTracker()
      case 'Workout Plan':
        return renderWorkout()
      case 'Progress':
        return renderProgress()
      default:
        return renderDashboard()
    }
  }

  if (authChecking) {
    return (
      <div style={{ padding: 48, textAlign: 'center' }}>
        Checking your session...
      </div>
    )
  }

  
  if (!user) {
    return (
      <div className="auth-page">
        <div className="auth-container">

          <div className="auth-brand-panel">
            <div className="auth-brand-logo">
              <span className="auth-logo-icon">✦</span>
              <span>FitNourish<span className="auth-logo-ai"> AI</span></span>
            </div>

            <div className="auth-brand-content">
              <div className="auth-tag">
                ✧ YOUR PERSONAL WELLNESS COMPANION
              </div>

              <h1>
                Your health.
                <br />
                Your journey.
                <br />
                <span>Better every day.</span>
              </h1>

              <p>
                Discover smarter nutrition, AI-powered
                food recognition, and personalized
                fitness tracking — all in one place.
              </p>

              <div className="auth-feature-list">
                <div>
                  <span>✦</span>
                  AI-Powered Food Recognition
                </div>
                <div>
                  <span>◎</span>
                  Smart Nutrition Tracking
                </div>
                <div>
                  <span>↗</span>
                  Personalized Fitness Insights
                </div>
              </div>
            </div>

            <div className="auth-brand-footer">
              <span>✦ BUILT FOR A HEALTHIER YOU</span>
              <span>FITNOURISH AI</span>
            </div>

            <div className="auth-orb auth-orb-one" />
            <div className="auth-orb auth-orb-two" />
            <div className="auth-orb auth-orb-three" />
          </div>

          <div className="auth-form-panel">
            <div className="auth-form-container">

              <div className="auth-mobile-logo">
                ✦ FitNourish AI
              </div>

              <div className="auth-welcome-icon">
                ✦
              </div>

              <div className="auth-form-heading">
                <span className="auth-eyebrow">
                  YOUR WELLNESS STARTS HERE
                </span>

                <h2>
                  {authMode === 'login'
                    ? 'Welcome back!'
                    : 'Create your account'}
                </h2>

                <p>
                  {authMode === 'login'
                    ? 'Great to see you again. Log in to continue your wellness journey.'
                    : 'Join FitNourish AI and start building healthier habits today.'}
                </p>
              </div>

              <form
                className="auth-form"
                onSubmit={submitAuth}
              >
                {authMode === 'register' && (
                  <div className="auth-field">
                    <label htmlFor="auth-name">
                      Full Name
                    </label>

                    <div className="auth-input-wrapper">
                      <span className="auth-input-icon">♙</span>

                      <input
                        id="auth-name"
                        type="text"
                        placeholder="Enter your full name"
                        value={authForm.name}
                        required
                        minLength={2}
                        autoComplete="name"
                        onChange={(event) =>
                          setAuthForm({
                            ...authForm,
                            name: event.target.value,
                          })
                        }
                      />
                    </div>
                  </div>
                )}

                <div className="auth-field">
                  <label htmlFor="auth-email">
                    Email Address
                  </label>

                  <div className="auth-input-wrapper">
                    <span className="auth-input-icon">✉</span>

                    <input
                      id="auth-email"
                      type="email"
                      placeholder="Enter your email"
                      value={authForm.email}
                      required
                      autoComplete="email"
                      onChange={(event) =>
                        setAuthForm({
                          ...authForm,
                          email: event.target.value,
                        })
                      }
                    />
                  </div>
                </div>

                <div className="auth-field">
                  <label htmlFor="auth-password">
                    Password
                  </label>

                  <div className="auth-input-wrapper">
                    <span className="auth-input-icon">♧</span>

                    <input
                      id="auth-password"
                      type="password"
                      placeholder={
                        authMode === 'login'
                          ? 'Enter your password'
                          : 'Create a strong password'
                      }
                      value={authForm.password}
                      required
                      minLength={8}
                      autoComplete={
                        authMode === 'register'
                          ? 'new-password'
                          : 'current-password'
                      }
                      onChange={(event) =>
                        setAuthForm({
                          ...authForm,
                          password: event.target.value,
                        })
                      }
                    />
                  </div>
                </div>

                {authError && (
                  <div className="auth-message" role="status">
                    {authError}
                  </div>
                )}

                <button
                  type="submit"
                  className="auth-submit-button"
                  disabled={authBusy}
                >
                  <span>
                    {authBusy
                      ? 'Please wait...'
                      : authMode === 'login'
                        ? 'Sign In'
                        : 'Create Account'}
                  </span>

                  <span className="auth-button-arrow">
                    →
                  </span>
                </button>
              </form>

              <div className="auth-switch">
                {authMode === 'login'
                  ? "Don't have an account?"
                  : 'Already have an account?'}

                <button
                  type="button"
                  onClick={() => {
                    setAuthError('')
                    setAuthForm((previous) => ({
                      ...previous,
                      password: '',
                    }))
                    setAuthMode(
                      authMode === 'login'
                        ? 'register'
                        : 'login'
                    )
                  }}
                >
                  {authMode === 'login'
                    ? 'Create an account'
                    : 'Sign in'}
                </button>
              </div>

              <div className="auth-bottom-line">
                <span>✦</span>
                Powered by AI. Designed for you.
              </div>
            </div>
          </div>

        </div>
      </div>
    )
  }


  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">✦</div>
          <div>
            <h2>AI Fitness and nutrition Tracker</h2>
            <span>SMART HEALTH PLATFORM</span>
          </div>
        </div>

        <p className="nav-heading">MENU</p>

        <nav className="nav-list">
          {menuItems.map((item) => (
            <button
              type="button"
              key={item.label}
              className={`nav-item ${
                activeMenu === item.label ? 'active' : ''
              }`}
              onClick={() => {
                setActiveMenu(item.label)
                setError('')
                setSuccess('')
                setHistoryError('')
                setRefreshMessage('')
              }}
            >
              <span>{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <button
            type="button"
            className="nav-item"
            onClick={logout}
            style={{ width: '100%', marginBottom: 12 }}
          >
            Logout
          </button>
          <div className="ai-status">
            <span />
            {apiStatus}
          </div>
          <p>AE-MobileNetV2 + CBAM</p>
          <small>101-class food classification</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div>
            <p className="eyebrow">YOUR PERSONAL HEALTH SPACE</p>
            <h1>{activeMenu}</h1>
          </div>

          <button
            type="button"
            className="profile-chip"
            onClick={() => setActiveMenu('My Profile')}
          >
            <div className="avatar">
              {(profile.name.trim()[0] || 'U').toUpperCase()}
            </div>
            <div>
              <strong>{profile.name || 'My Account'}</strong>
              <span>Fitness journey</span>
            </div>
          </button>
        </header>

        {renderPage()}

        <footer className="app-footer">
          <span>FitNourish AI · AI-Powered Fitness & Nutrition</span>
          <span>AE-MobileNetV2 + CBAM</span>
        </footer>
      </main>
    </div>
  )
}

export default App
