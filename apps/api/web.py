def get_web_app_html() -> str:
    return """<!DOCTYPE html>
<html lang="ru">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Панель ассистента</title>
    <style>
      :root {
        --bg: #f4efe5;
        --panel: rgba(255, 252, 247, 0.92);
        --panel-strong: #fffaf2;
        --ink: #1f1d1a;
        --muted: #6f6558;
        --line: rgba(83, 63, 39, 0.14);
        --accent: #b85c38;
        --accent-dark: #8a3f20;
        --success: #205b41;
        --shadow: 0 24px 60px rgba(88, 61, 32, 0.16);
      }

      * {
        box-sizing: border-box;
      }

      body {
        margin: 0;
        min-height: 100vh;
        font-family: Georgia, "Times New Roman", serif;
        color: var(--ink);
        background:
          radial-gradient(circle at top left, rgba(184, 92, 56, 0.16), transparent 30%),
          radial-gradient(circle at right 20%, rgba(32, 91, 65, 0.12), transparent 28%),
          linear-gradient(180deg, #f7f2e8 0%, var(--bg) 100%);
      }

      .shell {
        width: min(1120px, calc(100% - 32px));
        margin: 32px auto;
        display: grid;
        gap: 20px;
      }

      .hero,
      .panel {
        background: var(--panel);
        border: 1px solid var(--line);
        border-radius: 24px;
        box-shadow: var(--shadow);
        backdrop-filter: blur(12px);
      }

      .hero {
        padding: 28px;
      }

      .eyebrow {
        margin: 0 0 10px;
        color: var(--accent-dark);
        font-size: 12px;
        letter-spacing: 0.16em;
        text-transform: uppercase;
      }

      h1 {
        margin: 0;
        font-size: clamp(2rem, 5vw, 4rem);
        line-height: 0.95;
        font-weight: 600;
      }

      .hero p {
        margin: 16px 0 0;
        max-width: 760px;
        color: var(--muted);
        font-size: 18px;
        line-height: 1.5;
      }

      .layout {
        display: grid;
        gap: 20px;
        grid-template-columns: 1.1fr 0.9fr;
      }

      .panel {
        padding: 22px;
      }

      h2 {
        margin: 0 0 14px;
        font-size: 1.25rem;
      }

      .subtle {
        margin: 0 0 18px;
        color: var(--muted);
        line-height: 1.45;
      }

      form {
        display: grid;
        gap: 16px;
      }

      .row {
        display: grid;
        gap: 14px;
        grid-template-columns: repeat(2, minmax(0, 1fr));
      }

      label {
        display: grid;
        gap: 8px;
        font-size: 14px;
        color: var(--muted);
      }

      input,
      select,
      textarea,
      button {
        font: inherit;
      }

      input,
      select,
      textarea {
        width: 100%;
        border: 1px solid var(--line);
        border-radius: 14px;
        padding: 12px 14px;
        background: var(--panel-strong);
        color: var(--ink);
      }

      textarea {
        min-height: 112px;
        resize: vertical;
      }

      button {
        border: 0;
        border-radius: 999px;
        padding: 14px 18px;
        background: linear-gradient(135deg, var(--accent) 0%, #c8784b 100%);
        color: white;
        cursor: pointer;
        font-weight: 600;
      }

      button:hover {
        filter: brightness(0.98);
      }

      button:disabled {
        cursor: wait;
        opacity: 0.75;
      }

      .meta {
        display: flex;
        flex-wrap: wrap;
        gap: 10px;
        margin-bottom: 16px;
      }

      .dashboard-grid {
        display: grid;
        gap: 16px;
        grid-template-columns: repeat(4, minmax(0, 1fr));
      }

      .dashboard-card {
        border: 1px solid var(--line);
        border-radius: 20px;
        padding: 16px;
        background: var(--panel-strong);
      }

      .dashboard-card strong {
        display: block;
        font-size: 13px;
        color: var(--accent-dark);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 10px;
      }

      .dashboard-card .big {
        font-size: 2rem;
        font-weight: 700;
      }

      .pill {
        padding: 8px 12px;
        border-radius: 999px;
        background: rgba(184, 92, 56, 0.08);
        color: var(--accent-dark);
        font-size: 13px;
      }

      .result-card {
        border: 1px solid var(--line);
        border-radius: 18px;
        padding: 16px;
        background: var(--panel-strong);
        margin-top: 14px;
      }

      .result-card h3 {
        margin: 0 0 10px;
        font-size: 15px;
        color: var(--accent-dark);
        letter-spacing: 0.04em;
        text-transform: uppercase;
      }

      .result-card p,
      .result-card ul {
        margin: 0;
        line-height: 1.5;
      }

      .result-card ul {
        padding-left: 18px;
      }

      .status {
        min-height: 24px;
        color: var(--muted);
        font-size: 14px;
      }

      .status.error {
        color: #8f1f1f;
      }

      .status.success {
        color: var(--success);
      }

      pre {
        margin: 0;
        white-space: pre-wrap;
        word-break: break-word;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
        font-size: 13px;
      }

      @media (max-width: 900px) {
        .dashboard-grid,
        .layout,
        .row {
          grid-template-columns: 1fr;
        }

        .shell {
          width: min(100% - 20px, 1120px);
          margin: 16px auto 28px;
        }
      }
    </style>
  </head>
  <body>
    <main class="shell">
      <section class="hero">
        <p class="eyebrow">Панель ассистента</p>
        <h1>Пробуй ассистента без отдельного фронтенд-проекта.</h1>
        <p>
          Эта страница напрямую работает с текущим backend и позволяет запускать
          сценарии <code>Ежедневный бриф</code> и <code>Подготовка ко встрече</code>, а теперь еще и разбирать <code>Follow-up inbox</code>.
        </p>
      </section>

      <section class="panel">
        <h2>Домашний экран</h2>
        <p class="subtle">
          Быстрый обзор того, что ассистент уже знает, что недавно делал и какой следующий шаг сейчас выглядит самым полезным.
        </p>
        <div class="row" style="margin-bottom:16px;">
          <label>
            ID пользователя
            <input id="dashboard-user-id" value="demo-user" />
          </label>
          <label>
            Рабочее пространство
            <select id="dashboard-workspace">
              <option value="work">Работа</option>
              <option value="personal">Личное</option>
            </select>
          </label>
        </div>
        <button id="dashboard-load-button" type="button">Обновить обзор</button>
        <div id="dashboard-status" class="status"></div>
        <div class="dashboard-grid" style="margin-top:16px;">
          <div class="dashboard-card">
            <strong>Закрепленная память</strong>
            <div id="dashboard-pinned-count" class="big">0</div>
          </div>
          <div class="dashboard-card">
            <strong>Последние запуски</strong>
            <div id="dashboard-runs-count" class="big">0</div>
          </div>
          <div class="dashboard-card">
            <strong>Активные follow-up'ы</strong>
            <div id="dashboard-follow-ups-count" class="big">0</div>
          </div>
          <div class="dashboard-card">
            <strong>Документы в базе</strong>
            <div id="dashboard-knowledge-count" class="big">0</div>
          </div>
          <div class="dashboard-card">
            <strong>Профильная память</strong>
            <ul id="dashboard-profile-memory"><li>Пока пусто.</li></ul>
          </div>
          <div class="dashboard-card">
            <strong>Проектная память</strong>
            <ul id="dashboard-project-memory"><li>Пока пусто.</li></ul>
          </div>
        </div>
        <div class="layout" style="margin-top:16px;">
          <div class="result-card">
            <h3>Последние сценарии</h3>
            <ul id="dashboard-recent-runs"><li>Пока нет запусков.</li></ul>
          </div>
          <div class="result-card">
            <h3>Активный inbox</h3>
            <ul id="dashboard-follow-up-titles"><li>Пока нет follow-up'ов.</li></ul>
          </div>
          <div class="result-card">
            <h3>Что сделать дальше</h3>
            <ul id="dashboard-quick-actions"><li>Пока нет рекомендаций.</li></ul>
          </div>
        </div>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>База знаний</h2>
          <p class="subtle">
            Здесь ассистент синхронизирует базу из <code>Notes</code> и <code>OmniFocus</code>. Источники подключаются только в read-only режиме: ассистент читает записи и задачи, но ничего не меняет в самих приложениях.
          </p>

          <form id="knowledge-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>

            <div style="display:flex; gap:12px; flex-wrap:wrap;">
              <button id="knowledge-ingest-button" type="submit">Обновить базу из источников</button>
              <button id="knowledge-load-button" type="button">Обновить список</button>
            </div>
            <div id="knowledge-status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Состояние базы знаний</h2>
          <div class="result-card">
            <h3>Последние документы</h3>
            <div id="knowledge-documents"><p>Документы пока не загружены.</p></div>
          </div>
          <div class="result-card">
            <h3>Последние прогоны</h3>
            <div id="knowledge-runs"><p>Прогоны индексации пока не загружены.</p></div>
          </div>
        </section>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>Запуск ежедневного брифа</h2>
          <p class="subtle">
            Используй <strong>manual</strong>, если хочешь сам передать контекст,
            <strong>tools</strong>, если backend должен собрать демо-контекст в read-only режиме,
            и <strong>hybrid</strong>, если нужен смешанный вариант.
          </p>

          <form id="daily-brief-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label>
                Дата
                <input name="date" type="text" inputmode="numeric" placeholder="ГГГГ-ММ-ДД" required />
              </label>
              <label>
                Провайдер
                <select name="provider">
                  <option value="local">Локальный</option>
                  <option value="openai">OpenAI</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label>
                Источник контекста
                <select name="context_source">
                  <option value="manual">Ручной</option>
                  <option value="tools">Инструменты</option>
                  <option value="hybrid">Гибридный</option>
                </select>
              </label>
              <label>
                Приоритеты
                <textarea name="priorities" placeholder="По одному пункту на строку">Подготовить недельный обзор
Разблокировать план найма</textarea>
              </label>
            </div>

            <label>
              Встречи
              <textarea name="meetings" placeholder="По одной встрече на строку">09:30 Синк с руководителями
14:00 Звонок с партнером</textarea>
            </label>

            <label>
              Неотвеченные треды
              <textarea name="unanswered_threads" placeholder="По одному треду на строку">Ответить финансовому директору
Вернуться к продуктовому мемо</textarea>
            </label>

            <label>
              Заметки
              <textarea name="notes" placeholder="По одной заметке на строку">Освободить вторую половину дня под глубокую работу
Проверить планы поездки до вечера</textarea>
            </label>

            <button id="submit-button" type="submit">Сформировать бриф</button>
            <div id="status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Результат</h2>
          <p class="subtle">
            Ниже показывается реальный ответ API от <code>/agent-runs/daily-brief</code>.
          </p>
          <div class="meta" id="meta"></div>
          <div class="result-card">
            <h3>Сводка</h3>
            <p id="summary">Пока ничего не сгенерировано.</p>
          </div>
          <div class="result-card">
            <h3>Фокус</h3>
            <ul id="focus-items"><li>Ожидание первого запуска.</li></ul>
          </div>
          <div class="result-card">
            <h3>Риски</h3>
            <ul id="risks"><li>Пока нет рисков для отображения.</li></ul>
          </div>
          <div class="result-card">
            <h3>Следующие шаги</h3>
            <ul id="follow-ups"><li>Пока нет следующих шагов.</li></ul>
          </div>
          <div class="result-card">
            <h3>Использованные заметки</h3>
            <ul id="daily-knowledge-used"><li>Пока заметки не использовались.</li></ul>
          </div>
          <div class="result-card">
            <h3>Сырой JSON</h3>
            <pre id="raw-json">{}</pre>
          </div>
        </section>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>Подготовка ко встрече</h2>
          <p class="subtle">
            Этот сценарий помогает быстро собрать brief по участнику, проекту и вопросам,
            которые нужно закрыть на встрече.
          </p>

          <form id="meeting-prep-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label>
                Дата
                <input name="date" type="text" inputmode="numeric" placeholder="ГГГГ-ММ-ДД" required />
              </label>
              <label>
                Провайдер
                <select name="provider">
                  <option value="local">Локальный</option>
                  <option value="openai">OpenAI</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label>
                Название встречи
                <input name="title" value="Quarterly planning" required />
              </label>
              <label>
                Участник
                <input name="attendee" value="Anna Petrova" required />
              </label>
            </div>

            <div class="row">
              <label>
                Источник контекста
                <select name="context_source">
                  <option value="manual">Ручной</option>
                  <option value="tools">Инструменты</option>
                  <option value="hybrid">Гибридный</option>
                </select>
              </label>
              <label>
                Повестка
                <textarea name="agenda" placeholder="По одному пункту на строку">Приоритеты квартала
Риски по найму
Следующие шаги</textarea>
              </label>
            </div>

            <label>
              Заметки по участнику
              <textarea name="attendee_notes" placeholder="По одной заметке на строку">Любит четкие договоренности
Ожидает конкретных owner'ов</textarea>
            </label>

            <label>
              Заметки по проекту
              <textarea name="project_notes" placeholder="По одной заметке на строку">Есть риск распыления фокуса
Нужно сократить число параллельных инициатив</textarea>
            </label>

            <label>
              Открытые вопросы
              <textarea name="open_questions" placeholder="По одному вопросу на строку">Кто владелец найма в этом квартале?
Что считаем главным риском на ближайший месяц?</textarea>
            </label>

            <button id="meeting-submit-button" type="submit">Подготовить встречу</button>
            <div id="meeting-status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Результат подготовки</h2>
          <p class="subtle">
            Ниже показывается реальный ответ API от <code>/agent-runs/meeting-prep</code>.
          </p>
          <div class="meta" id="meeting-meta"></div>
          <div class="result-card">
            <h3>Сводка</h3>
            <p id="meeting-summary">Пока ничего не сгенерировано.</p>
          </div>
          <div class="result-card">
            <h3>Кратко по участнику</h3>
            <ul id="attendee-brief"><li>Ожидание первого запуска.</li></ul>
          </div>
          <div class="result-card">
            <h3>Ключевые темы</h3>
            <ul id="talking-points"><li>Пока нет тем для отображения.</li></ul>
          </div>
          <div class="result-card">
            <h3>Риски</h3>
            <ul id="meeting-risks"><li>Пока нет рисков для отображения.</li></ul>
          </div>
          <div class="result-card">
            <h3>Вопросы на встречу</h3>
            <ul id="suggested-questions"><li>Пока нет вопросов.</li></ul>
          </div>
          <div class="result-card">
            <h3>Использованные заметки</h3>
            <ul id="meeting-knowledge-used"><li>Пока заметки не использовались.</li></ul>
          </div>
          <div class="result-card">
            <h3>Сырой JSON</h3>
            <pre id="meeting-raw-json">{}</pre>
          </div>
        </section>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>Follow-up inbox</h2>
          <p class="subtle">
            Сюда автоматически складываются следующие шаги из брифов и подготовки ко встречам. Можно быстро перевести пункт в работу, отложить или закрыть.
          </p>

          <form id="follow-up-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label style="display:flex; align-items:center; gap:12px; color:var(--ink);">
                <input name="include_done" type="checkbox" />
                Показывать завершенные
              </label>
              <div></div>
            </div>

            <button id="follow-up-load-button" type="submit">Обновить inbox</button>
            <div id="follow-up-status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Активные пункты</h2>
          <div id="follow-up-list" class="result-card">
            <p>Inbox пока не загружен.</p>
          </div>
        </section>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>Память ассистента</h2>
          <p class="subtle">
            Здесь можно сохранить важные факты, предпочтения и проектный контекст, чтобы ассистент
            использовал их в брифах и подготовке ко встречам.
          </p>

          <form id="memory-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>

            <div class="row">
              <label>
                Тип памяти
                <select name="kind">
                  <option value="profile">Профиль</option>
                  <option value="project">Проект</option>
                  <option value="episodic">Эпизод</option>
                </select>
              </label>
              <label>
                Источник
                <input name="source" value="web-ui" required />
              </label>
            </div>

            <div class="row">
              <label>
                Краткое описание
                <input name="summary" value="Люблю короткие решения и четкие договоренности" required />
              </label>
              <label>
                Чувствительность
                <select name="sensitivity">
                  <option value="low">Низкая</option>
                  <option value="internal" selected>Внутренняя</option>
                  <option value="sensitive">Чувствительная</option>
                </select>
              </label>
            </div>

            <label>
              Полный текст
              <textarea name="content" placeholder="Что ассистенту важно помнить">Пользователь предпочитает короткие резюме, явные owner'ы и конкретные сроки.</textarea>
            </label>

            <div class="row">
              <label>
                Уверенность
                <input name="confidence" type="number" min="0" max="1" step="0.1" value="0.8" />
              </label>
              <label style="display:flex; align-items:center; gap:12px; color:var(--ink);">
                <input name="is_pinned" type="checkbox" checked />
                Закрепить
              </label>
            </div>

            <div style="display:flex; gap:12px; flex-wrap:wrap;">
              <button id="memory-save-button" type="submit">Сохранить в память</button>
              <button id="memory-load-button" type="button">Обновить список</button>
            </div>
            <div id="memory-status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Сохраненные элементы памяти</h2>
          <p class="subtle">
            Это реальные записи из API <code>/memory</code>. Удаление тоже работает отсюда.
          </p>
          <div id="memory-list" class="result-card">
            <p>Пока память не загружена.</p>
          </div>
        </section>
      </section>

      <section class="layout">
        <section class="panel">
          <h2>История запусков</h2>
          <p class="subtle">
            Здесь отображаются последние сценарии ассистента по выбранному пользователю и рабочему пространству.
          </p>

          <form id="history-form">
            <div class="row">
              <label>
                ID пользователя
                <input name="user_id" value="demo-user" required />
              </label>
              <label>
                Рабочее пространство
                <select name="workspace">
                  <option value="work">Работа</option>
                  <option value="personal">Личное</option>
                </select>
              </label>
            </div>
            <button id="history-load-button" type="submit">Загрузить историю</button>
            <div id="history-status" class="status"></div>
          </form>
        </section>

        <section class="panel">
          <h2>Последние run'ы</h2>
          <div id="history-list" class="result-card">
            <p>История пока не загружена.</p>
          </div>
          <div class="result-card">
            <h3>Детали выбранного run</h3>
            <pre id="history-details">{}</pre>
          </div>
        </section>
      </section>
    </main>

    <script>
      const form = document.getElementById("daily-brief-form");
      const statusEl = document.getElementById("status");
      const submitButton = document.getElementById("submit-button");
      const summaryEl = document.getElementById("summary");
      const focusItemsEl = document.getElementById("focus-items");
      const risksEl = document.getElementById("risks");
      const followUpsEl = document.getElementById("follow-ups");
      const rawJsonEl = document.getElementById("raw-json");
      const metaEl = document.getElementById("meta");
      const dailyKnowledgeUsedEl = document.getElementById("daily-knowledge-used");
      const meetingForm = document.getElementById("meeting-prep-form");
      const meetingStatusEl = document.getElementById("meeting-status");
      const meetingSubmitButton = document.getElementById("meeting-submit-button");
      const meetingSummaryEl = document.getElementById("meeting-summary");
      const attendeeBriefEl = document.getElementById("attendee-brief");
      const talkingPointsEl = document.getElementById("talking-points");
      const meetingRisksEl = document.getElementById("meeting-risks");
      const suggestedQuestionsEl = document.getElementById("suggested-questions");
      const meetingRawJsonEl = document.getElementById("meeting-raw-json");
      const meetingMetaEl = document.getElementById("meeting-meta");
      const meetingKnowledgeUsedEl = document.getElementById("meeting-knowledge-used");
      const memoryForm = document.getElementById("memory-form");
      const memoryStatusEl = document.getElementById("memory-status");
      const memoryListEl = document.getElementById("memory-list");
      const memoryLoadButton = document.getElementById("memory-load-button");
      const memorySaveButton = document.getElementById("memory-save-button");
      const historyForm = document.getElementById("history-form");
      const historyStatusEl = document.getElementById("history-status");
      const historyListEl = document.getElementById("history-list");
      const historyDetailsEl = document.getElementById("history-details");
      const dashboardUserIdEl = document.getElementById("dashboard-user-id");
      const dashboardWorkspaceEl = document.getElementById("dashboard-workspace");
      const dashboardLoadButton = document.getElementById("dashboard-load-button");
      const dashboardStatusEl = document.getElementById("dashboard-status");
      const dashboardPinnedCountEl = document.getElementById("dashboard-pinned-count");
      const dashboardRunsCountEl = document.getElementById("dashboard-runs-count");
      const dashboardFollowUpsCountEl = document.getElementById("dashboard-follow-ups-count");
      const dashboardKnowledgeCountEl = document.getElementById("dashboard-knowledge-count");
      const dashboardProfileMemoryEl = document.getElementById("dashboard-profile-memory");
      const dashboardProjectMemoryEl = document.getElementById("dashboard-project-memory");
      const dashboardRecentRunsEl = document.getElementById("dashboard-recent-runs");
      const dashboardFollowUpTitlesEl = document.getElementById("dashboard-follow-up-titles");
      const dashboardQuickActionsEl = document.getElementById("dashboard-quick-actions");
      const followUpForm = document.getElementById("follow-up-form");
      const followUpStatusEl = document.getElementById("follow-up-status");
      const followUpListEl = document.getElementById("follow-up-list");
      const followUpLoadButton = document.getElementById("follow-up-load-button");
      const knowledgeForm = document.getElementById("knowledge-form");
      const knowledgeStatusEl = document.getElementById("knowledge-status");
      const knowledgeDocumentsEl = document.getElementById("knowledge-documents");
      const knowledgeRunsEl = document.getElementById("knowledge-runs");
      const knowledgeIngestButton = document.getElementById("knowledge-ingest-button");
      const knowledgeLoadButton = document.getElementById("knowledge-load-button");

      const today = new Date().toISOString().slice(0, 10);
      form.elements.date.value = today;
      meetingForm.elements.date.value = today;

      function normalizeDate(value) {
        const trimmed = value.trim();
        if (/^\d{4}-\d{2}-\d{2}$/.test(trimmed)) {
          return trimmed;
        }

        const slashMatch = trimmed.match(/^(\d{2})\/(\d{2})\/(\d{4})$/);
        if (slashMatch) {
          const [, day, month, year] = slashMatch;
          return `${year}-${month}-${day}`;
        }

        const dotMatch = trimmed.match(/^(\d{2})\.(\d{2})\.(\d{4})$/);
        if (dotMatch) {
          const [, day, month, year] = dotMatch;
          return `${year}-${month}-${day}`;
        }

        throw new Error("Используй формат даты ГГГГ-ММ-ДД, ДД/ММ/ГГГГ или ДД.ММ.ГГГГ.");
      }

      function toLines(value) {
        return value
          .split("\\n")
          .map((line) => line.trim())
          .filter(Boolean);
      }

      function renderList(element, items, fallbackText) {
        element.innerHTML = "";
        const values = items && items.length ? items : [fallbackText];
        values.forEach((item) => {
          const li = document.createElement("li");
          li.textContent = item;
          element.appendChild(li);
        });
      }

      function renderMeta(data) {
        metaEl.innerHTML = "";
        [
          `провайдер: ${data.provider}`,
          `контекст: ${data.context_source}`,
          `инструменты: ${data.tools_used.length ? data.tools_used.join(", ") : "нет"}`,
          `inbox: ${data.inbox_items_created} новых`,
          `run_id: ${data.run_id}`,
        ].forEach((text) => {
          const item = document.createElement("span");
          item.className = "pill";
          item.textContent = text;
          metaEl.appendChild(item);
        });
      }

      function escapeHtml(value) {
        return String(value)
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll(">", "&gt;")
          .replaceAll('"', "&quot;")
          .replaceAll("'", "&#39;");
      }

      function formatKnowledgeSource(value) {
        if (value === "apple_notes") {
          return "Notes";
        }
        if (value === "omnifocus") {
          return "OmniFocus";
        }
        if (value === "local_notes") {
          return "Локальные заметки";
        }
        return value;
      }

      async function readError(response) {
        const contentType = response.headers.get("content-type") || "";
        if (contentType.includes("application/json")) {
          const data = await response.json();
          if (Array.isArray(data.detail)) {
            return data.detail.map((item) => item.msg || JSON.stringify(item)).join("; ");
          }
          if (typeof data.detail === "string") {
            return data.detail;
          }
          return JSON.stringify(data, null, 2);
        }

        const text = await response.text();
        return text || `Запрос завершился ошибкой со статусом ${response.status}`;
      }

      async function loadMemoryList() {
        const userId = memoryForm.elements.user_id.value.trim();
        const workspace = memoryForm.elements.workspace.value;

        memoryStatusEl.textContent = "Загружаю память...";
        memoryStatusEl.className = "status";

        try {
          const params = new URLSearchParams({ user_id: userId, workspace, limit: "20" });
          const response = await fetch(`/memory?${params.toString()}`);
          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();
          if (!data.items.length) {
            memoryListEl.innerHTML = "<p>Для этого пользователя память пока пуста.</p>";
          } else {
            memoryListEl.innerHTML = data.items
              .map(
                (item) => `
                  <div class="result-card" style="margin-top:12px;">
                    <h3>${escapeHtml(item.summary)}</h3>
                    <p><strong>Тип:</strong> ${escapeHtml(item.kind)} | <strong>Источник:</strong> ${escapeHtml(item.source)}</p>
                    <p style="margin-top:8px;">${escapeHtml(item.content)}</p>
                    <p style="margin-top:8px;"><strong>Чувствительность:</strong> ${escapeHtml(item.sensitivity)} | <strong>Уверенность:</strong> ${item.confidence}</p>
                    <button type="button" data-memory-id="${escapeHtml(item.id)}" class="memory-delete-button" style="margin-top:12px;">Удалить</button>
                  </div>
                `,
              )
              .join("");
          }

          memoryStatusEl.textContent = "Память загружена.";
          memoryStatusEl.className = "status success";
        } catch (error) {
          memoryStatusEl.textContent = error.message;
          memoryStatusEl.className = "status error";
        }
      }

      async function loadHistory() {
        const userId = historyForm.elements.user_id.value.trim();
        const workspace = historyForm.elements.workspace.value;

        historyStatusEl.textContent = "Загружаю историю...";
        historyStatusEl.className = "status";

        try {
          const params = new URLSearchParams({ user_id: userId, workspace, limit: "10" });
          const response = await fetch(`/history?${params.toString()}`);
          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();
          if (!data.items.length) {
            historyListEl.innerHTML = "<p>История запусков пока пуста.</p>";
            historyDetailsEl.textContent = "{}";
          } else {
            historyListEl.innerHTML = data.items
              .map(
                (item) => `
                  <button
                    type="button"
                    data-run-id="${escapeHtml(item.run_id)}"
                    class="result-card"
                    style="width:100%; text-align:left; margin-top:12px; background:var(--panel-strong); color:var(--ink);"
                  >
                    <strong>${escapeHtml(item.summary)}</strong><br />
                    <span style="color:var(--muted);">
                      ${escapeHtml(item.created_at)} | ${escapeHtml(item.event_type)} | run_id: ${escapeHtml(item.run_id)}
                    </span>
                  </button>
                `,
              )
              .join("");
          }

          historyStatusEl.textContent = "История загружена.";
          historyStatusEl.className = "status success";
        } catch (error) {
          historyStatusEl.textContent = error.message;
          historyStatusEl.className = "status error";
        }
      }

      async function loadDashboard() {
        dashboardStatusEl.textContent = "Обновляю обзор...";
        dashboardStatusEl.className = "status";

        try {
          const params = new URLSearchParams({
            user_id: dashboardUserIdEl.value.trim(),
            workspace: dashboardWorkspaceEl.value,
          });
          const response = await fetch(`/dashboard?${params.toString()}`);
          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();
          dashboardPinnedCountEl.textContent = String(data.pinned_memory_count);
          dashboardRunsCountEl.textContent = String(data.recent_runs_count);
          dashboardFollowUpsCountEl.textContent = String(data.open_follow_ups_count);
          dashboardKnowledgeCountEl.textContent = String(data.knowledge_documents_count);
          renderList(dashboardProfileMemoryEl, data.profile_memory, "Пока пусто.");
          renderList(dashboardProjectMemoryEl, data.project_memory, "Пока пусто.");
          renderList(dashboardRecentRunsEl, data.recent_run_summaries, "Пока нет запусков.");
          renderList(dashboardFollowUpTitlesEl, data.follow_up_titles, "Пока нет follow-up'ов.");
          renderList(dashboardQuickActionsEl, data.quick_actions, "Пока нет рекомендаций.");

          dashboardStatusEl.textContent = "Обзор обновлен.";
          dashboardStatusEl.className = "status success";
        } catch (error) {
          dashboardStatusEl.textContent = error.message;
          dashboardStatusEl.className = "status error";
        }
      }

      async function loadRunDetails(runId) {
        historyDetailsEl.textContent = "Загружаю детали...";
        try {
          const response = await fetch(`/history/${encodeURIComponent(runId)}`);
          if (!response.ok) {
            throw new Error(await readError(response));
          }
          const data = await response.json();
          historyDetailsEl.textContent = JSON.stringify(data, null, 2);
        } catch (error) {
          historyDetailsEl.textContent = error.message;
        }
      }

      async function loadFollowUps() {
        const userId = followUpForm.elements.user_id.value.trim();
        const workspace = followUpForm.elements.workspace.value;
        const includeDone = followUpForm.elements.include_done.checked;

        followUpStatusEl.textContent = "Загружаю inbox...";
        followUpStatusEl.className = "status";

        try {
          const params = new URLSearchParams({
            user_id: userId,
            workspace,
            include_done: String(includeDone),
            limit: "30",
          });
          const response = await fetch(`/follow-ups?${params.toString()}`);
          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();
          if (!data.items.length) {
            followUpListEl.innerHTML = "<p>Пока follow-up inbox пуст.</p>";
          } else {
            followUpListEl.innerHTML = data.items
              .map(
                (item) => `
                  <div class="result-card" style="margin-top:12px;">
                    <h3>${escapeHtml(item.title)}</h3>
                    <p><strong>Статус:</strong> ${escapeHtml(item.status)} | <strong>Приоритет:</strong> ${escapeHtml(item.priority)}</p>
                    <p style="margin-top:8px;"><strong>Источник:</strong> ${escapeHtml(item.source_label || item.source)}</p>
                    <p style="margin-top:8px;">${escapeHtml(item.details || "Без дополнительного описания.")}</p>
                    <div style="display:flex; gap:8px; flex-wrap:wrap; margin-top:12px;">
                      <button type="button" data-follow-up-id="${escapeHtml(item.id)}" data-follow-up-status="in_progress">В работу</button>
                      <button type="button" data-follow-up-id="${escapeHtml(item.id)}" data-follow-up-status="snoozed">Отложить</button>
                      <button type="button" data-follow-up-id="${escapeHtml(item.id)}" data-follow-up-status="done">Готово</button>
                    </div>
                  </div>
                `,
              )
              .join("");
          }

          followUpStatusEl.textContent = "Inbox обновлен.";
          followUpStatusEl.className = "status success";
        } catch (error) {
          followUpStatusEl.textContent = error.message;
          followUpStatusEl.className = "status error";
        }
      }

      async function loadKnowledgeOverview() {
        const userId = knowledgeForm.elements.user_id.value.trim();
        const workspace = knowledgeForm.elements.workspace.value;

        knowledgeStatusEl.textContent = "Загружаю базу знаний...";
        knowledgeStatusEl.className = "status";

        try {
          const params = new URLSearchParams({ user_id: userId, workspace, limit: "20" });
          const [docsResponse, runsResponse] = await Promise.all([
            fetch(`/knowledge/documents?${params.toString()}`),
            fetch(`/knowledge/runs?${params.toString()}`),
          ]);
          if (!docsResponse.ok) {
            throw new Error(await readError(docsResponse));
          }
          if (!runsResponse.ok) {
            throw new Error(await readError(runsResponse));
          }

          const docsData = await docsResponse.json();
          const runsData = await runsResponse.json();

          if (!docsData.items.length) {
            knowledgeDocumentsEl.innerHTML = "<p>Документы пока не проиндексированы.</p>";
          } else {
            knowledgeDocumentsEl.innerHTML = docsData.items
              .map(
                (item) => `
                  <div class="result-card" style="margin-top:12px;">
                    <h3>${escapeHtml(item.title)}</h3>
                    <p><strong>Источник:</strong> ${escapeHtml(formatKnowledgeSource(item.source))} | <strong>Путь:</strong> ${escapeHtml(item.source_path)}</p>
                    <p style="margin-top:8px;"><strong>Объем:</strong> ${item.content_length} символов | <strong>Чанков:</strong> ${item.chunk_count}</p>
                    <p style="margin-top:8px;"><strong>Обновлен:</strong> ${escapeHtml(item.updated_at)}</p>
                  </div>
                `,
              )
              .join("");
          }

          if (!runsData.items.length) {
            knowledgeRunsEl.innerHTML = "<p>Прогонов индексации пока нет.</p>";
          } else {
            knowledgeRunsEl.innerHTML = runsData.items
              .map(
                (item) => `
                  <div class="result-card" style="margin-top:12px;">
                    <h3>${escapeHtml(item.status)}</h3>
                    <p><strong>Источник:</strong> ${escapeHtml(formatKnowledgeSource(item.source))} | <strong>Корень:</strong> ${escapeHtml(item.root_path)}</p>
                    <p style="margin-top:8px;"><strong>Найдено:</strong> ${item.discovered_count} | <strong>Проиндексировано:</strong> ${item.indexed_count}</p>
                    <p style="margin-top:8px;"><strong>Старт:</strong> ${escapeHtml(item.started_at)}</p>
                  </div>
                `,
              )
              .join("");
          }

          knowledgeStatusEl.textContent = "База знаний загружена.";
          knowledgeStatusEl.className = "status success";
        } catch (error) {
          knowledgeStatusEl.textContent = error.message;
          knowledgeStatusEl.className = "status error";
        }
      }

      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        submitButton.disabled = true;
        statusEl.textContent = "Формирую ежедневный бриф...";
        statusEl.className = "status";

        try {
          const payload = {
            user_id: form.elements.user_id.value.trim(),
            workspace: form.elements.workspace.value,
            date: normalizeDate(form.elements.date.value),
            provider: form.elements.provider.value,
            context_source: form.elements.context_source.value,
            save_follow_ups: true,
            meetings: toLines(form.elements.meetings.value),
            unanswered_threads: toLines(form.elements.unanswered_threads.value),
            priorities: toLines(form.elements.priorities.value),
            notes: toLines(form.elements.notes.value),
          };

          const response = await fetch("/agent-runs/daily-brief", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });

          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();

          summaryEl.textContent = data.summary;
          renderList(focusItemsEl, data.focus_items, "Фокусные пункты не вернулись.");
          renderList(risksEl, data.risks, "Риски не вернулись.");
          renderList(followUpsEl, data.follow_ups, "Следующие шаги не вернулись.");
          renderList(dailyKnowledgeUsedEl, data.knowledge_used, "Заметки не использовались.");
          rawJsonEl.textContent = JSON.stringify(data, null, 2);
          renderMeta(data);

          statusEl.textContent = "Ежедневный бриф успешно сформирован.";
          statusEl.className = "status success";
          await loadFollowUps();
          await loadDashboard();
        } catch (error) {
          statusEl.textContent = error.message;
          statusEl.className = "status error";
        } finally {
          submitButton.disabled = false;
        }
      });

      meetingForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        meetingSubmitButton.disabled = true;
        meetingStatusEl.textContent = "Готовлю brief ко встрече...";
        meetingStatusEl.className = "status";

        try {
          const payload = {
            user_id: meetingForm.elements.user_id.value.trim(),
            workspace: meetingForm.elements.workspace.value,
            date: normalizeDate(meetingForm.elements.date.value),
            provider: meetingForm.elements.provider.value,
            context_source: meetingForm.elements.context_source.value,
            save_follow_ups: true,
            title: meetingForm.elements.title.value.trim(),
            attendee: meetingForm.elements.attendee.value.trim(),
            agenda: toLines(meetingForm.elements.agenda.value),
            attendee_notes: toLines(meetingForm.elements.attendee_notes.value),
            project_notes: toLines(meetingForm.elements.project_notes.value),
            open_questions: toLines(meetingForm.elements.open_questions.value),
          };

          const response = await fetch("/agent-runs/meeting-prep", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });

          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();

          meetingSummaryEl.textContent = data.summary;
          renderList(attendeeBriefEl, data.attendee_brief, "Краткий профиль не вернулся.");
          renderList(talkingPointsEl, data.talking_points, "Темы для встречи не вернулись.");
          renderList(meetingRisksEl, data.risks, "Риски не вернулись.");
          renderList(
            suggestedQuestionsEl,
            data.suggested_questions,
            "Вопросы для встречи не вернулись.",
          );
          renderList(meetingKnowledgeUsedEl, data.knowledge_used, "Заметки не использовались.");
          meetingRawJsonEl.textContent = JSON.stringify(data, null, 2);

          meetingMetaEl.innerHTML = "";
          [
            `провайдер: ${data.provider}`,
            `контекст: ${data.context_source}`,
            `инструменты: ${data.tools_used.length ? data.tools_used.join(", ") : "нет"}`,
            `inbox: ${data.inbox_items_created} новых`,
            `run_id: ${data.run_id}`,
          ].forEach((text) => {
            const item = document.createElement("span");
            item.className = "pill";
            item.textContent = text;
            meetingMetaEl.appendChild(item);
          });

          meetingStatusEl.textContent = "Подготовка ко встрече успешно сформирована.";
          meetingStatusEl.className = "status success";
          await loadFollowUps();
          await loadDashboard();
        } catch (error) {
          meetingStatusEl.textContent = error.message;
          meetingStatusEl.className = "status error";
        } finally {
          meetingSubmitButton.disabled = false;
        }
      });

      memoryForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        memorySaveButton.disabled = true;
        memoryStatusEl.textContent = "Сохраняю элемент памяти...";
        memoryStatusEl.className = "status";

        try {
          const payload = {
            user_id: memoryForm.elements.user_id.value.trim(),
            workspace: memoryForm.elements.workspace.value,
            kind: memoryForm.elements.kind.value,
            source: memoryForm.elements.source.value.trim(),
            summary: memoryForm.elements.summary.value.trim(),
            content: memoryForm.elements.content.value.trim(),
            sensitivity: memoryForm.elements.sensitivity.value,
            is_pinned: memoryForm.elements.is_pinned.checked,
            confidence: Number(memoryForm.elements.confidence.value),
          };

          const response = await fetch("/memory", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });

          if (!response.ok) {
            throw new Error(await readError(response));
          }

          memoryStatusEl.textContent = "Элемент памяти сохранен.";
          memoryStatusEl.className = "status success";
          await loadMemoryList();
        } catch (error) {
          memoryStatusEl.textContent = error.message;
          memoryStatusEl.className = "status error";
        } finally {
          memorySaveButton.disabled = false;
        }
      });

      memoryLoadButton.addEventListener("click", async () => {
        await loadMemoryList();
      });

      memoryListEl.addEventListener("click", async (event) => {
        const target = event.target;
        if (!(target instanceof HTMLElement)) {
          return;
        }

        const itemId = target.getAttribute("data-memory-id");
        if (!itemId) {
          return;
        }

        try {
          const response = await fetch(`/memory/${itemId}`, {
            method: "DELETE",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              user_id: memoryForm.elements.user_id.value.trim(),
              workspace: memoryForm.elements.workspace.value,
            }),
          });
          if (!response.ok) {
            throw new Error(await readError(response));
          }
          memoryStatusEl.textContent = "Элемент памяти удален.";
          memoryStatusEl.className = "status success";
          await loadMemoryList();
        } catch (error) {
          memoryStatusEl.textContent = error.message;
          memoryStatusEl.className = "status error";
        }
      });

      historyForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        await loadHistory();
      });

      followUpForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        followUpLoadButton.disabled = true;
        await loadFollowUps();
        followUpLoadButton.disabled = false;
      });

      knowledgeForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        knowledgeIngestButton.disabled = true;
        knowledgeStatusEl.textContent = "Обновляю базу из Notes и OmniFocus...";
        knowledgeStatusEl.className = "status";

        try {
          const payload = {
            user_id: knowledgeForm.elements.user_id.value.trim(),
            workspace: knowledgeForm.elements.workspace.value,
          };
          const response = await fetch("/knowledge/sync", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          if (!response.ok) {
            throw new Error(await readError(response));
          }

          const data = await response.json();
          const discovered = data.runs.reduce((sum, item) => sum + item.discovered_count, 0);
          const indexed = data.runs.reduce((sum, item) => sum + item.indexed_count, 0);
          const failed = data.runs.filter((item) => item.status !== "completed");
          const sourceNames = data.runs.map((item) => formatKnowledgeSource(item.source)).join(", ");

          if (failed.length) {
            knowledgeStatusEl.textContent = `Синхронизация завершилась с ошибками. Источники: ${sourceNames}. Найдено ${discovered}, проиндексировано ${indexed}.`;
            knowledgeStatusEl.className = "status error";
          } else {
            knowledgeStatusEl.textContent = `Синхронизация завершена. Источники: ${sourceNames}. Найдено ${discovered}, проиндексировано ${indexed}.`;
            knowledgeStatusEl.className = "status success";
          }
          await loadKnowledgeOverview();
        } catch (error) {
          knowledgeStatusEl.textContent = error.message;
          knowledgeStatusEl.className = "status error";
        } finally {
          knowledgeIngestButton.disabled = false;
        }
      });

      knowledgeLoadButton.addEventListener("click", async () => {
        await loadKnowledgeOverview();
      });

      dashboardLoadButton.addEventListener("click", async () => {
        await loadDashboard();
      });

      historyListEl.addEventListener("click", async (event) => {
        const target = event.target;
        if (!(target instanceof HTMLElement)) {
          return;
        }

        const button = target.closest("[data-run-id]");
        if (!(button instanceof HTMLElement)) {
          return;
        }

        const runId = button.getAttribute("data-run-id");
        if (!runId) {
          return;
        }

        await loadRunDetails(runId);
      });

      followUpListEl.addEventListener("click", async (event) => {
        const target = event.target;
        if (!(target instanceof HTMLElement)) {
          return;
        }

        const itemId = target.getAttribute("data-follow-up-id");
        const nextStatus = target.getAttribute("data-follow-up-status");
        if (!itemId || !nextStatus) {
          return;
        }

        try {
          const response = await fetch(`/follow-ups/${encodeURIComponent(itemId)}`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              user_id: followUpForm.elements.user_id.value.trim(),
              workspace: followUpForm.elements.workspace.value,
              status: nextStatus,
            }),
          });
          if (!response.ok) {
            throw new Error(await readError(response));
          }
          followUpStatusEl.textContent = "Статус follow-up обновлен.";
          followUpStatusEl.className = "status success";
          await loadFollowUps();
          await loadDashboard();
        } catch (error) {
          followUpStatusEl.textContent = error.message;
          followUpStatusEl.className = "status error";
        }
      });

      loadMemoryList();
      loadHistory();
      loadFollowUps();
      loadKnowledgeOverview();
      loadDashboard();
    </script>
  </body>
</html>
"""
