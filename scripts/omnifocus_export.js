function safeCall(fn, fallback) {
  try {
    return fn();
  } catch (error) {
    return fallback;
  }
}

function asText(value, fallback) {
  if (value === null || value === undefined) {
    return fallback;
  }
  return String(value);
}

function asIso(value) {
  if (!value) {
    return null;
  }

  try {
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) {
      return null;
    }
    return date.toISOString();
  } catch (error) {
    return null;
  }
}

function main() {
  const app = Application("OmniFocus");
  const result = [];
  const document = safeCall(() => app.defaultDocument(), null);
  const tasks = safeCall(() => document.flattenedTasks(), []);

  for (let index = 0; index < tasks.length; index += 1) {
    const task = tasks[index];
    const completed = Boolean(safeCall(() => task.completed(), false));
    const dropped = Boolean(safeCall(() => task.dropped(), false));

    if (completed || dropped) {
      continue;
    }

    const project = safeCall(() => task.containingProject(), null);
    const projectName = project ? asText(safeCall(() => project.name(), ""), "") : "";
    const folderObject = project ? safeCall(() => project.folder(), null) : null;
    const folderName = folderObject ? asText(safeCall(() => folderObject.name(), ""), "") : "";

    result.push({
      external_id: asText(safeCall(() => task.id(), `task-${index}`), `task-${index}`),
      title: asText(safeCall(() => task.name(), "Без названия"), "Без названия"),
      note: asText(safeCall(() => task.note(), ""), ""),
      project: projectName,
      folder: folderName,
      status: "available",
      due_date: asIso(safeCall(() => task.dueDate(), null)),
      defer_date: asIso(safeCall(() => task.deferDate(), null)),
      flagged: Boolean(safeCall(() => task.flagged(), false)),
    });
  }

  return JSON.stringify(result);
}

main();
