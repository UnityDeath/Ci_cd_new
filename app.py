# app.py
# Веб-интерфейс экспертной системы на Flask
from flask import Flask, request, render_template_string
from engine import ExpertEngine
import kb

app = Flask(__name__)
engine = ExpertEngine(kb.rules())

def get_relevance_level(score, max_score):
    """
    Преобразует числовую оценку в понятный уровень релевантности.
    """
    """
    Преобразует числовую оценку в понятный уровень релевантности.
    """
    if max_score <= 0:
        return ("Нет данных", 0)
    
    percentage = (score / max_score) * 100 if max_score > 0 else 0
    
    if percentage >= 90:
        return ("Идеально подходит", 5)
    elif percentage >= 75:
        return ("Отлично подходит", 4)
    elif percentage >= 60:
        return ("Хорошо подходит", 3)
    elif percentage >= 40:
        return ("Подходит", 2)
    elif percentage >= 20:
        return ("Частично подходит", 1)
    else:
        return ("Слабо подходит", 0)

TEMPLATE = '''
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Экспертная система — подбор страны для отдыха</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <style>
    :root { 
      --accent: #2b7cff; 
      --accent-dark: #1a4fb8;
      --bg: #f7f7f9; 
      --success: #4CAF50;
      --warning: #FF9800;
      --danger: #f44336;
      --text: #222;
      --text-light: #666;
      --border: #ddd;
      --card-bg: #fff;
    }
    
    * {
      box-sizing: border-box;
    }
    
    body { 
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; 
      margin: 0; 
      padding: 20px; 
      background: var(--bg); 
      color: var(--text);
      line-height: 1.6;
    }
    
    .container { 
      max-width: 1200px; 
      margin: auto; 
      background: var(--card-bg); 
      padding: 30px; 
      border-radius: 16px; 
      box-shadow: 0 8px 30px rgba(0,0,0,0.08);
    }
    
    h1 { 
      margin-top: 0; 
      color: var(--accent-dark);
      font-size: 2.2em;
      margin-bottom: 10px;
    }
    
    .subtitle {
      color: var(--text-light);
      margin-bottom: 30px;
      font-size: 1.1em;
    }
    
    .form-section {
      margin-bottom: 30px;
      padding-bottom: 25px;
      border-bottom: 1px solid var(--border);
    }
    
    .form-section:last-of-type {
      border-bottom: none;
    }
    
    .section-title {
      font-size: 1.3em;
      font-weight: 600;
      margin-bottom: 15px;
      color: var(--accent-dark);
      display: flex;
      align-items: center;
      gap: 10px;
    }
    
    .section-title::before {
      content: "•";
      color: var(--accent);
      font-size: 1.5em;
    }
    
    label.field { 
      display: block; 
      margin-top: 18px; 
      font-weight: 600;
      color: var(--text);
    }
    
    select, input[type="text"] { 
      margin-top: 8px; 
      padding: 12px 15px; 
      width: 100%; 
      border-radius: 10px; 
      border: 2px solid var(--border); 
      font-size: 1em;
      background: white;
      transition: all 0.2s ease;
    }
    
    select:focus, input[type="text"]:focus {
      outline: none;
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(43, 124, 255, 0.1);
    }
    
    .activities { 
      display: flex; 
      flex-wrap: wrap; 
      gap: 10px; 
      margin-top: 12px; 
    }
    
    .act { 
      padding: 12px 20px; 
      border-radius: 50px; 
      border: 2px solid var(--border); 
      background: white; 
      cursor: pointer; 
      transition: all 0.2s ease; 
      user-select: none;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
    .act:hover {
      transform: translateY(-2px);
      border-color: var(--accent);
      box-shadow: 0 4px 12px rgba(43, 124, 255, 0.15);
    }
    
    .act.active { 
      background: #e8f0ff; 
      border-color: var(--accent); 
      color: var(--accent-dark); 
      box-shadow: 0 4px 15px rgba(43,124,255,0.2);
    }
    
    .act input { 
      display: none; 
    }
    
    .controls { 
      margin-top: 20px; 
      display: flex; 
      gap: 15px; 
      align-items: center;
      flex-wrap: wrap;
    }
    
    .btn { 
      padding: 12px 24px; 
      border-radius: 10px; 
      border: none; 
      cursor: pointer; 
      font-weight: 600;
      font-size: 1em;
      transition: all 0.2s ease;
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }
    
    .btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    
    .btn.primary { 
      background: linear-gradient(135deg, var(--accent), var(--accent-dark)); 
      color: white; 
    }
    
    .btn.primary:hover {
      box-shadow: 0 6px 20px rgba(43, 124, 255, 0.3);
    }
    
    .btn.ghost { 
      background: white; 
      border: 2px solid var(--accent); 
      color: var(--accent); 
    }
    
    .btn.ghost:hover {
      background: #f0f7ff;
    }
    
    .checkbox-group {
      margin-top: 20px;
      padding: 15px;
      background: #f9f9f9;
      border-radius: 10px;
    }
    
    .checkbox-group label {
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      padding: 5px 0;
    }
    
    .checkbox-group input[type="checkbox"] {
      width: 20px;
      height: 20px;
      accent-color: var(--accent);
    }
    
    .result { 
      margin-top: 40px; 
      background: linear-gradient(135deg, #f0f7ff, #f9fcff); 
      padding: 25px; 
      border-radius: 16px; 
      border: 1px solid rgba(43, 124, 255, 0.1);
    }
    
    .result h2 {
      margin-top: 0;
      color: var(--accent-dark);
      font-size: 1.8em;
      padding-bottom: 15px;
      border-bottom: 2px solid rgba(43, 124, 255, 0.1);
    }
    
    .rec { 
      background: white; 
      padding: 20px; 
      border-radius: 12px; 
      margin-bottom: 20px; 
      box-shadow: 0 4px 15px rgba(0,0,0,0.05);
      border-left: 4px solid var(--accent);
      transition: transform 0.2s ease;
    }
    
    .rec:hover {
      transform: translateY(-3px);
      box-shadow: 0 8px 25px rgba(0,0,0,0.1);
    }
    
    .rec-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      margin-bottom: 15px;
      flex-wrap: wrap;
      gap: 15px;
    }
    
    .country-name {
      font-size: 1.5em;
      font-weight: 700;
      color: var(--accent-dark);
      margin: 0;
    }
    
    .relevance-info {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      min-width: 200px;
    }
    
    .match-score {
      font-size: 1.1em;
      font-weight: 600;
      color: var(--accent);
    }
    
    .match-percentage {
      font-size: 2em;
      font-weight: 700;
      color: var(--accent-dark);
      line-height: 1;
    }
    
    .stars {
      display: flex;
      gap: 4px;
      margin: 8px 0;
    }
    
    .star {
      color: #ddd;
      font-size: 1.3em;
    }
    
    .star.filled {
      color: #FFC107;
    }
    
    .match-level {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 20px;
      font-size: 0.85em;
      font-weight: 600;
      margin-top: 5px;
    }
    
    .level-5 { background: var(--success); color: white; }
    .level-4 { background: #8BC34A; color: white; }
    .level-3 { background: var(--warning); color: #333; }
    .level-2 { background: #FF9800; color: white; }
    .level-1 { background: #FF5722; color: white; }
    .level-0 { background: #f5f5f5; color: var(--text-light); }
    
    .reasons-list {
      margin-top: 15px;
      padding-top: 15px;
      border-top: 1px solid var(--border);
    }
    
    .reasons-list strong {
      color: var(--accent-dark);
      display: block;
      margin-bottom: 10px;
    }
    
    .reasons-list ul {
      margin: 0;
      padding-left: 20px;
    }
    
    .reasons-list li {
      margin-bottom: 8px;
      padding-left: 5px;
    }
    
    .warnings-section {
      margin-top: 20px;
      background: #fffaf0;
      border: 1px solid #ffd54f;
      border-radius: 10px;
      padding: 15px;
    }
    
    .warning-item {
      padding: 10px 15px;
      margin: 8px 0;
      background: #fff8e1;
      border-left: 4px solid #ffb300;
      border-radius: 6px;
      display: flex;
      align-items: flex-start;
      gap: 10px;
    }
    
    .warning-icon {
      font-size: 1.2em;
      color: #ff9800;
      flex-shrink: 0;
    }
    
    .warning-text {
      flex-grow: 1;
      color: #5d4037;
    }
    
    .nuances-section {
      margin-top: 15px;
      background: #f3e5f5;
      border: 1px solid #ba68c8;
      border-radius: 10px;
      padding: 15px;
    }
    
    .nuance-item {
      padding: 10px 15px;
      margin: 8px 0;
      background: #f3e5f5;
      border-left: 4px solid #ab47bc;
      border-radius: 6px;
      display: flex;
      align-items: flex-start;
      gap: 10px;
    }
    
    .nuance-icon {
      font-size: 1.2em;
      color: #7b1fa2;
      flex-shrink: 0;
    }
    
    .nuance-text {
      flex-grow: 1;
      color: #4a148c;
    }

    .reasons-list li:last-child {
      margin-bottom: 0;
    }
    
    .proof-trace {
      margin-top: 30px;
      background: white;
      padding: 20px;
      border-radius: 12px;
      box-shadow: 0 4px 15px rgba(0,0,0,0.05);
    }
    
    .proof-trace h3 {
      margin-top: 0;
      color: var(--accent-dark);
      font-size: 1.4em;
      margin-bottom: 15px;
    }
    
    .proof-trace ol {
      margin: 0;
      padding-left: 20px;
    }
    
    .proof-trace li {
      margin-bottom: 15px;
      padding-bottom: 15px;
      border-bottom: 1px solid var(--border);
    }
    
    .proof-trace li:last-child {
      margin-bottom: 0;
      padding-bottom: 0;
      border-bottom: none;
    }
    
    .rule-name {
      font-weight: 600;
      color: var(--accent-dark);
      display: block;
      margin-bottom: 5px;
    }
    
    .rule-desc {
      font-size: 0.95em;
      color: var(--text-light);
      padding-left: 10px;
      border-left: 3px solid var(--accent);
      padding: 8px 0 8px 12px;
      background: #f9f9f9;
      border-radius: 0 8px 8px 0;
    }
    
    .no-results {
      text-align: center;
      padding: 40px;
      color: var(--text-light);
    }
    
    .no-results h3 {
      color: var(--warning);
      margin-bottom: 10px;
    }
    
    @media (max-width: 768px) {
      .container {
        padding: 20px;
      }
      
      .rec-header {
        flex-direction: column;
        align-items: flex-start;
      }
      
      .relevance-info {
        align-items: flex-start;
      }
      
      .activities {
        gap: 8px;
      }
      
      .act {
        padding: 10px 16px;
        font-size: 0.95em;
      }
      
      .controls {
        flex-direction: column;
        align-items: stretch;
      }
      
      .btn {
        width: 100%;
        justify-content: center;
      }
    }
    
    @media (max-width: 480px) {
      body {
        padding: 10px;
      }
      
      h1 {
        font-size: 1.8em;
      }
      
      .section-title {
        font-size: 1.2em;
      }
    }
  </style>
</head>
<body>
<div class="container">
  <h1>🌍 Экспертная система: подбор страны для отдыха</h1>
  <p class="subtitle">Ответьте на несколько вопросов, и мы подберем идеальные направления для вашего отпуска</p>

  <form method="post" id="prefsForm" onsubmit="syncActivities();">
    
    <div class="form-section">
      <div class="section-title">📅 Когда планируете отдых?</div>
      <label class="field">Сезон
        <select name="season">
          <option value="any" {% if form_data.season == "any" %}selected{% endif %}>любой</option>
          <option value="summer" {% if form_data.season == "summer" %}selected{% endif %}>лето</option>
          <option value="winter" {% if form_data.season == "winter" %}selected{% endif %}>зима</option>
          <option value="spring" {% if form_data.season == "spring" %}selected{% endif %}>весна</option>
          <option value="autumn" {% if form_data.season == "autumn" %}selected{% endif %}>осень</option>
        </select>
      </label>
    </div>
    
    <div class="form-section">
      <div class="section-title">💰 Ваш бюджет</div>
      <label class="field">Уровень расходов
        <select name="budget">
          <option value="low" {% if form_data.budget == "low" %}selected{% endif %}>низкий (эконом)</option>
          <option value="medium" {% if form_data.budget == "medium" %}selected{% endif %}>средний (комфорт)</option>
          <option value="high" {% if form_data.budget == "high" %}selected{% endif %}>высокий (премиум)</option>
        </select>
      </label>
    </div>
    
    <div class="form-section">
      <div class="section-title">👥 Тип поездки</div>
      <label class="field">С кем едете?
        <select name="travel_type">
          <option value="solo" {% if form_data.travel_type == "solo" %}selected{% endif %}>один/одна</option>
          <option value="couple" {% if form_data.travel_type == "couple" %}selected{% endif %}>пара</option>
          <option value="family" {% if form_data.travel_type == "family" %}selected{% endif %}>семья с детьми</option>
          <option value="friends" {% if form_data.travel_type == "friends" %}selected{% endif %}>с друзьями</option>
          <option value="adventure" {% if form_data.travel_type == "adventure" %}selected{% endif %}>приключение</option>
          <option value="romantic" {% if form_data.travel_type == "romantic" %}selected{% endif %}>романтический отпуск</option>
        </select>
      </label>
    </div>
    
    <div class="form-section">
      <div class="section-title">🎯 Чем хотите заняться?</div>
      <p style="margin-top: 0; color: var(--text-light); font-size: 0.95em;">Можно выбрать несколько вариантов</p>
      
      <div class="activities" id="activities" role="group" aria-label="Выбор активностей">
        {% for act in ['beach', 'culture', 'hiking', 'skiing', 'nightlife', 'diving', 'safari', 'wellness', 'party', 'shopping', 'nature', 'spa', 'relaxation'] %}
          <div class="act {% if act in form_data.activities %}active{% endif %}" 
               data-value="{{ act }}" 
               tabindex="0" 
               role="button" 
               aria-pressed="{% if act in form_data.activities %}true{% else %}false{% endif %}">
            {% if act == "beach" %}🏖️ Пляж
            {% elif act == "culture" %}🏛️ Культура
            {% elif act == "hiking" %}🥾 Походы
            {% elif act == "skiing" %}⛷️ Лыжи
            {% elif act == "nightlife" %}🌃 Ночная жизнь
            {% elif act == "diving" %}🤿 Дайвинг
            {% elif act == "safari" %}🦁 Сафари
            {% elif act == "wellness" %}🧘 Велнес
            {% elif act == "party" %}🎉 Вечеринки
            {% elif act == "shopping" %}🛍️ Шоппинг
            {% elif act == "nature" %}🌳 Природа
            {% elif act == "spa" %}💆 Спа
            {% elif act == "relaxation" %}😌 Релакс
            {% endif %}
          </div>
        {% endfor %}
      </div>
      
      <input type="hidden" name="activities" id="activitiesInput" value="{{ form_data.activities|join(',') }}">

      <div class="controls">
        <button type="button" class="btn ghost" id="selectAll" title="Выбрать все активности">
          <span>✓</span> Выбрать все
        </button>
        <button type="button" class="btn ghost" id="clearAll" title="Сбросить все активности">
          <span>✕</span> Сбросить
        </button>
      </div>
    </div>
    
    <div class="form-section">
      <div class="section-title">🌡️ Климатические предпочтения</div>
      <label class="field">Предпочитаемый климат
        <select name="climate">
          <option value="any" {% if form_data.climate == "any" %}selected{% endif %}>любой</option>
          <option value="tropical" {% if form_data.climate == "tropical" %}selected{% endif %}>тропический (жарко и влажно)</option>
          <option value="dry" {% if form_data.climate == "dry" %}selected{% endif %}>сухой (мало осадков)</option>
          <option value="temperate" {% if form_data.climate == "temperate" %}selected{% endif %}>умеренный (мягкий)</option>
          <option value="continental" {% if form_data.climate == "continental" %}selected{% endif %}>континентальный (четкие сезоны)</option>
          <option value="cold" {% if form_data.climate == "cold" %}selected{% endif %}>холодный (прохладно)</option>
        </select>
      </label>
    </div>
    
    <div class="form-section">
      <div class="section-title">✈️ Параметры перелета</div>
      <label class="field">Максимальное время перелёта
        <select name="max_flight_time">
          <option value="any" {% if form_data.max_flight_time == "any" %}selected{% endif %}>любое</option>
          <option value="short" {% if form_data.max_flight_time == "short" %}selected{% endif %}>до 3 часов</option>
          <option value="medium" {% if form_data.max_flight_time == "medium" %}selected{% endif %}>3-6 часов</option>
          <option value="long" {% if form_data.max_flight_time == "long" %}selected{% endif %}>6+ часов</option>
        </select>
      </label>
    </div>
    
    <div class="form-section">
      <div class="section-title">🛡️ Дополнительные предпочтения</div>
      <div class="checkbox-group">
        <label>
          <input type="checkbox" name="prefer_safety" value="true" 
                 {% if form_data.prefer_safety %}checked{% endif %}>
          <span>Безопасность - главный приоритет</span>
        </label>
        <label>
          <input type="checkbox" name="prefer_all_inclusive" value="true"
                 {% if form_data.prefer_all_inclusive %}checked{% endif %}>
          <span>Предпочитаю отели all-inclusive</span>
        </label>
        <label>
          <input type="checkbox" name="prefer_luxury" value="true"
                 {% if form_data.prefer_luxury %}checked{% endif %}>
          <span>Ищу люксовый отдых</span>
        </label>
      </div>
    </div>
    
    <div style="margin-top: 30px; padding-top: 20px; border-top: 2px solid var(--accent);">
      <button class="btn primary" type="submit">
        <span>✨</span> Получить рекомендации
      </button>
      <button type="reset" class="btn ghost" onclick="resetForm()">
        <span>🔄</span> Сбросить форму
      </button>
    </div>
  </form>

  {% if recs %}
  <div class="result" role="region" aria-live="polite">
    <h2>🎯 Рекомендации подобраны специально для вас</h2>
    
    {% if recs %}
      {% for item in recs %}
      <div class="rec">
        <div class="rec-header">
          <div>
            <h3 class="country-name">{{ item.country }}</h3>
            <div class="stars" aria-label="Рейтинг соответствия: {{ item.stars }} из 5 звезд">
              {% for i in range(5) %}
                <span class="star {% if i < item.stars %}filled{% endif %}">★</span>
              {% endfor %}
            </div>
            <span class="match-level level-{{ item.stars }}">{{ item.level }}</span>
          </div>
          
          <div class="relevance-info">
            <div class="match-percentage">{{ "%.0f"|format(item.percentage) }}%</div>
            <div class="match-score">совпадение с вашими критериями</div>
            <div style="font-size: 0.9em; color: var(--text-light); margin-top: 5px;">
              Балл: {{ "%.1f"|format(item.score) }}
            </div>
          </div>
        </div>
        
        <div class="reasons-list">
          <strong>📋 Почему эта страна вам подходит:</strong>
          <ul>
            {% for reason in item.reasons %}
              <li>{{ reason }}</li>
            {% endfor %}
          </ul>
        </div>

        {% if item.warnings %}
        <div class="warnings-section">
          <strong>⚠️ Обратите внимание:</strong>
          {% for warning in item.warnings %}
            <div class="warning-item">
              <span class="warning-icon">⚠️</span>
              <span class="warning-text">{{ warning }}</span>
            </div>
          {% endfor %}
        </div>
        {% endif %}
        
        {% if item.nuances %}
        <div class="nuances-section">
          <strong>💡 Нюансы относительно ваших параметров:</strong>
          {% for nuance in item.nuances %}
            <div class="nuance-item">
              <span class="nuance-icon">💡</span>
              <span class="nuance-text">{{ nuance }}</span>
            </div>
          {% endfor %}
        </div>
        {% endif %}
      </div>
      {% endfor %}
    {% else %}
      <div class="no-results">
        <h3>😔 Подходящих стран не найдено</h3>
        <p>Попробуйте изменить критерии поиска, например:</p>
        <ul style="text-align: left; display: inline-block;">
          <li>Расширьте бюджет</li>
          <li>Выберите больше активностей</li>
          <li>Измените предпочитаемый сезон</li>
        </ul>
      </div>
    {% endif %}
    
    {% if proof %}
    <div class="proof-trace">
      <h3>🔍 Как система приняла решение</h3>
      <p style="color: var(--text-light); font-size: 0.95em; margin-bottom: 20px;">
        Ниже перечислены все правила, которые сработали при анализе ваших предпочтений
      </p>
      <ol>
        {% for rname in proof %}
          <li>
            <span class="rule-name">{{ rname }}</span>
            {% if rname in rule_desc %}
              <div class="rule-desc">{{ rule_desc[rname] }}</div>
            {% endif %}
          </li>
        {% endfor %}
      </ol>
    </div>
    {% endif %}
  </div>
  {% endif %}
</div>

<script>
  // Инициализация переменных
  const activitiesContainer = document.getElementById("activities");
  const activitiesInput = document.getElementById("activitiesInput");
  const selectAllBtn = document.getElementById("selectAll");
  const clearAllBtn = document.getElementById("clearAll");
  const form = document.getElementById("prefsForm");
  
  // Получаем все элементы активностей
  const activityElements = Array.from(activitiesContainer.querySelectorAll(".act"));
  
  // Функция для установки активности элемента
  function setActivityActive(element, isActive) {
    if (isActive) {
      element.classList.add("active");
      element.setAttribute("aria-pressed", "true");
    } else {
      element.classList.remove("active");
      element.setAttribute("aria-pressed", "false");
    }
  }
  
  // Функция синхронизации скрытого поля с выбранными активностями
  function syncActivities() {
    const selectedActivities = activityElements
      .filter(el => el.classList.contains("active"))
      .map(el => el.getAttribute("data-value"));
    
    activitiesInput.value = selectedActivities.join(",");
    console.log("Синхронизировано активностей:", selectedActivities.length);
  }
  
  // Обработчики кликов по активностям
  activityElements.forEach(activity => {
    activity.addEventListener("click", function(e) {
      e.preventDefault();
      const isActive = this.classList.contains("active");
      setActivityActive(this, !isActive);
      syncActivities();
    });
    
    // Поддержка клавиатуры
    activity.addEventListener("keydown", function(e) {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        const isActive = this.classList.contains("active");
        setActivityActive(this, !isActive);
        syncActivities();
      }
    });
  });
  
  // Кнопка "Выбрать все"
  selectAllBtn.addEventListener("click", function() {
    activityElements.forEach(activity => {
      setActivityActive(activity, true);
    });
    syncActivities();
  });
  
  // Кнопка "Сбросить"
  clearAllBtn.addEventListener("click", function() {
    activityElements.forEach(activity => {
      setActivityActive(activity, false);
    });
    syncActivities();
  });
  
  // Синхронизация при отправке формы (на всякий случай)
  form.addEventListener("submit", function(e) {
    syncActivities();
    
    // Небольшая задержка для отладки
    console.log("Форма отправляется с данными:", {
      activities: activitiesInput.value,
      season: form.season.value,
      budget: form.budget.value,
      travel_type: form.travel_type.value,
      climate: form.climate.value,
      max_flight_time: form.max_flight_time.value
    });
  });
  
  // Функция сброса формы
  function resetForm() {
    // Очищаем активности
    activityElements.forEach(activity => {
      setActivityActive(activity, false);
    });
    syncActivities();
    
    // Сбрасываем остальные поля (стандартный reset)
    form.reset();
    
    console.log("Форма сброшена");
  }
  
  // Инициализация при загрузке страницы
  document.addEventListener("DOMContentLoaded", function() {
    // Восстанавливаем выбранные активности из скрытого поля
    const currentActivities = activitiesInput.value.split(",").filter(a => a);
    if (currentActivities.length > 0) {
      activityElements.forEach(activity => {
        const activityValue = activity.getAttribute("data-value");
        if (currentActivities.includes(activityValue)) {
          setActivityActive(activity, true);
        }
      });
    }
    
    console.log("Форма инициализирована. Выбрано активностей:", currentActivities.length);
  });
</script>
</body>
</html>
'''

@app.route("/", methods=["GET", "POST"])
def index():
    """
    Основной обработчик веб-интерфейса.
    """
    # Данные формы по умолчанию
    form_data = {
        "season": "any",
        "budget": "medium",
        "travel_type": "solo",
        "activities": [],
        "climate": "any",
        "max_flight_time": "any",
        "prefer_safety": True,
        "prefer_all_inclusive": False,
        "prefer_luxury": False
    }
    
    recs = None
    proof = None
    rule_desc = kb.rule_descriptions
    
    if request.method == "POST":
        # Получаем данные из формы
        activities_raw = request.form.get("activities", "")
        activities_list = [a.strip() for a in activities_raw.split(",") if a.strip()]
        
        # Обновляем form_data данными из формы
        form_data = {
            "season": request.form.get("season", "any"),
            "budget": request.form.get("budget", "medium"),
            "travel_type": request.form.get("travel_type", "solo"),
            "activities": activities_list,
            "climate": request.form.get("climate", "any"),
            "max_flight_time": request.form.get("max_flight_time", "any"),
            "prefer_safety": request.form.get("prefer_safety") == "true",
            "prefer_all_inclusive": request.form.get("prefer_all_inclusive") == "true",
            "prefer_luxury": request.form.get("prefer_luxury") == "true"
        }
        
        # Подготавливаем факты для экспертной системы
        facts = {
            "season": form_data["season"],
            "budget": form_data["budget"],
            "travel_type": form_data["travel_type"],
            "activities": form_data["activities"],
            "climate": form_data["climate"],
            "max_flight_time": form_data["max_flight_time"],
            "prefer_safety": form_data["prefer_safety"],
            "prefer_all_inclusive": form_data["prefer_all_inclusive"],
            "prefer_luxury": form_data["prefer_luxury"]
        }
        
        # Запускаем экспертную систему
        try:
            results = engine.run(facts)
            
            if results:
                max_score = max([d["score"] for _, d in results])
            else:
                max_score = 1
            
            recs = []
            for country, data in results:
                level_text, stars = get_relevance_level(data["score"], max_score)
                percentage = (data["score"] / max_score * 100) if max_score > 0 else 0
                
                # Добавляем нюансы (анализируем несоответствия)
                nuances = analyze_nuances(country, facts, data)
                
                recs.append({
                    "country": country,
                    "score": data["score"],
                    "level": level_text,
                    "stars": stars,
                    "percentage": percentage,
                    "reasons": data["reasons"][:10],
                    "warnings": data.get("warnings", [])[:3],  # Ограничиваем количество предупреждений
                    "nuances": nuances[:3]  # Ограничиваем количество нюансов
                })
            
            proof = engine.proof_trace
            
        except Exception as e:
            # В случае ошибки выводим сообщение
            import traceback
            print(f"Ошибка при выполнении экспертной системы: {e}")
            print(traceback.format_exc())
            recs = [{
                "country": "Ошибка системы",
                "score": 0,
                "level": "Ошибка",
                "stars": 0,
                "percentage": 0,
                "reasons": [f"Произошла ошибка при обработке запроса: {str(e)}"]
            }]
    
    # Рендерим шаблон с данными формы и результатами
    return render_template_string(
        TEMPLATE, 
        recs=recs, 
        proof=proof, 
        rule_desc=rule_desc,
        form_data=form_data
    )

def analyze_nuances(country, facts, country_data):
    """Анализирует нюансы и несоответствия для конкретной страны"""
    nuances = []
    user_activities = set(facts.get('activities', []))
    budget = facts.get('budget')
    travel_type = facts.get('travel_type')
    
    # Анализ несоответствий по активностям
    activity_mismatches = {
        "Thailand": {
            "skiing": "🏔️ Хотя вы выбрали лыжи, Таиланд — тропическая страна без горнолыжных курортов",
            "safari": "🦁 В Таиланде нет классического африканского сафари, только национальные парки"
        },
        "Maldives": {
            "hiking": "🥾 Мальдивы — плоские атоллы, хайкинг здесь невозможен",
            "culture": "🏛️ Культурных достопримечательностей на Мальдивах мало",
            "skiing": "⛷️ Без снега и гор — не для лыжного отдыха"
        },
        "Switzerland": {
            "beach": "🏖️ Пляжный отдых в Швейцарии ограничен озерами",
            "diving": "🤿 Дайвинг в швейцарских озерах специфичен"
        },
        "Norway": {
            "beach": "🏖️ Норвежские пляжи скорее для созерцания, чем для купания",
            "spa": "💆 Спа-инфраструктура развита меньше, чем в Австрии или Швейцарии"
        },
        "Japan": {
            "safari": "🦁 Японские национальные парки отличаются от африканских сафари",
            "party": "🎉 Ночная жизнь в Японии имеет свою специфику"
        },
        "Egypt": {
            "skiing": "⛷️ Пустынный климат Египта не подходит для горнолыжного спорта",
            "hiking": "🥾 Хайкинг ограничен пустынными маршрутами"
        },
        "Iceland": {
            "beach": "🏖️ Исландские пляжи каменистые, вода очень холодная",
            "shopping": "🛍️ Шоппинг не является сильной стороной Исландии"
        }
    }
    
    # Проверяем конкретные несоответствия для страны
    if country in activity_mismatches:
        for activity, nuance in activity_mismatches[country].items():
            if activity in user_activities:
                nuances.append(nuance)
    
    # Общие нюансы по бюджету
    expensive_countries = ["Switzerland", "Norway", "Iceland", "Japan", "Singapore", "Dubai"]
    if budget == 'low' and country in expensive_countries:
        nuances.append(f"💰 Отдых в {country} требует значительного бюджета даже для экономного варианта")
    
    if budget == 'high' and country in ["Vietnam", "Cambodia", "Laos", "Bulgaria"]:
        nuances.append(f"💎 В {country} вы сможете позволить себе больше, чем в других странах с таким же бюджетом")
    
    # Нюансы по типу поездки
    if travel_type == 'solo' and country in ["Maldives", "Seychelles", "Mauritius"]:
        nuances.append("👤 Эти направления больше ориентированы на пары и семьи, чем на одиночных путешественников")
    
    if travel_type == 'family' and country in ["Ibiza", "Mykonos", "Las Vegas"]:
        nuances.append("👨‍👩‍👧‍👦 Это больше party-направления, чем семейные курорты")
    
    # Сезонные нюансы
    season = facts.get('season')
    if season == 'winter' and country in ["Spain", "Italy", "Greece", "Turkey", "Portugal"]:
        if 'beach' in user_activities:
            nuances.append("❄️ Зимой пляжный отдых в этих странах ограничен — вода холодная, многие пляжные услуги недоступны")
    
    if season == 'summer' and country in ["Switzerland", "Austria", "France"]:
        if 'skiing' in user_activities:
            nuances.append("☀️ Летом горнолыжные курорты закрыты, доступны только ледниковые трассы")
    
    return nuances

if __name__ == "__main__":
    # Запуск Flask приложения
    app.run(debug=True, host="0.0.0.0", port=5000)