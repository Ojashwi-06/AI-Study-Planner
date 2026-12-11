import React, { useState, useEffect } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [examDate, setExamDate] = useState("");
  const [dailyHours, setDailyHours] = useState("");
  const [plan, setPlan] = useState(null);
  const [progress, setProgress] = useState(0);
  const [selectedDay, setSelectedDay] = useState(null);

  // Calculate progress when plan changes
  useEffect(() => {
    if (plan && plan.length > 0) {
      const completedDays = plan.filter(p => p.completed).length;
      const totalDays = plan.length;
      setProgress(Math.round((completedDays / totalDays) * 100));
    }
  }, [plan]);

  const submitForm = async (e) => {
    e.preventDefault();

    const formData = new FormData();
    formData.append("file", file);
    formData.append("exam_date", examDate);
    formData.append("daily_hours", dailyHours);

    try {
      const res = await fetch("http://127.0.0.1:8000/generate-ai-plan", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();
      // Add completed property to each plan item
      const planWithCompletion = data.plan.map(item => ({
        ...item,
        completed: false
      }));
      setPlan(planWithCompletion);
    } catch (err) {
      alert("Backend not running");
    }
  };

  const toggleDayCompletion = (index) => {
    const updatedPlan = [...plan];
    updatedPlan[index].completed = !updatedPlan[index].completed;
    setPlan(updatedPlan);
  };

  const getDayOfWeek = (dateString) => {
    const days = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    const date = new Date(dateString);
    return days[date.getDay()];
  };

  return (
    <div className="app-overlay">
      <div className="app-shell">
        <div className="app-title">📚 AI Study Planner</div>

        <form className="glass-form" onSubmit={submitForm}>
          <div className="form-block full">
            <label>📄 Syllabus PDF</label>
            <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} required />
          </div>

          <div className="form-row">
            <div className="form-block">
              <label>📅 Exam Date</label>
              <input type="date" value={examDate} onChange={(e) => setExamDate(e.target.value)} required />
            </div>

            <div className="form-block">
              <label>⏱️ Study Hours / Day</label>
              <input
                type="number"
                step="0.5"
                min="1"
                max="12"
                value={dailyHours}
                onChange={(e) => setDailyHours(e.target.value)}
                required
              />
            </div>
          </div>

          <button className="submit-btn">✨ Generate Study Plan</button>
        </form>

        {/* Progress Bar */}
        {plan && (
          <div className="progress-section">
            <div className="progress-header">
              <span>📊 Study Progress</span>
              <span className="progress-percent">{progress}%</span>
            </div>
            <div className="progress-bar">
              <div 
                className="progress-fill" 
                style={{ width: `${progress}%` }}
              ></div>
            </div>
            <div className="progress-stats">
              <span>📅 {plan.length} days total</span>
              <span>✅ {plan.filter(p => p.completed).length} days completed</span>
            </div>
          </div>
        )}

        {/* Calendar View */}
        {plan && (
          <div className="calendar-section">
            <div className="calendar-title">🗓️ Study Calendar</div>
            
            {/* Calendar Grid */}
            <div className="calendar-grid">
              {plan.map((p, i) => (
                <div 
                  className={`calendar-day ${p.completed ? 'completed' : ''} ${selectedDay === i ? 'selected' : ''}`}
                  key={i}
                  onClick={() => setSelectedDay(i)}
                >
                  <div className="day-header">
                    <span className="day-date">{p.date.split('-')[2]}</span>
                    <span className="day-name">{getDayOfWeek(p.date)}</span>
                  </div>
                  <div className="day-content">
                    <div className="day-topic">{p.topic}</div>
                    <div className="day-hours">⏱️ {p.hours} hrs</div>
                  </div>
                  <button 
                    className={`complete-btn ${p.completed ? 'completed' : ''}`}
                    onClick={(e) => {
                      e.stopPropagation();
                      toggleDayCompletion(i);
                    }}
                  >
                    {p.completed ? '✓ Completed' : 'Mark Complete'}
                  </button>
                </div>
              ))}
            </div>

            {/* Selected Day Details */}
            {selectedDay !== null && plan[selectedDay] && (
              <div className="day-detail-card">
                <div className="detail-header">
                  <h3>📖 Day {selectedDay + 1} Details</h3>
                  <button className="close-btn" onClick={() => setSelectedDay(null)}>×</button>
                </div>
                <div className="detail-content">
                  <div className="detail-item">
                    <strong>Date:</strong> {plan[selectedDay].date}
                  </div>
                  <div className="detail-item">
                    <strong>Topic:</strong> {plan[selectedDay].topic}
                  </div>
                  <div className="detail-item">
                    <strong>Study Hours:</strong> {plan[selectedDay].hours} hours
                  </div>
                  <div className="detail-item">
                    <strong>Status:</strong> 
                    <span className={`status ${plan[selectedDay].completed ? 'completed' : 'pending'}`}>
                      {plan[selectedDay].completed ? '✓ Completed' : '⏳ Pending'}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default App;