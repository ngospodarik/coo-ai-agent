function stripHtml(html) {
  return String(html || "")
    .replace(/<br\s*\/?>/gi, "\n")
    .replace(/<\/p>/gi, "\n\n")
    .replace(/<[^>]+>/g, " ")
    .replace(/\u00a0/g, " ")
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function safeCall(fn, fallback) {
  try {
    return fn();
  } catch (error) {
    return fallback;
  }
}

function main() {
  const app = Application("Notes");
  const result = [];
  const accounts = safeCall(() => app.accounts(), []);

  for (let i = 0; i < accounts.length; i += 1) {
    const account = accounts[i];
    const accountName = safeCall(() => account.name(), "Unknown Account");
    const folders = safeCall(() => account.folders(), []);

    for (let j = 0; j < folders.length; j += 1) {
      const folder = folders[j];
      const folderName = safeCall(() => folder.name(), "Notes");
      const notes = safeCall(() => folder.notes(), []);

      for (let k = 0; k < notes.length; k += 1) {
        const note = notes[k];
        const title = safeCall(() => note.name(), "Untitled");
        const body = stripHtml(safeCall(() => note.body(), ""));
        const noteId = safeCall(() => note.id(), `${accountName}/${folderName}/${title}`);

        result.push({
          external_id: String(noteId),
          account: String(accountName),
          folder: String(folderName),
          title: String(title),
          content: String(body),
        });
      }
    }
  }

  return JSON.stringify(result);
}

main();
