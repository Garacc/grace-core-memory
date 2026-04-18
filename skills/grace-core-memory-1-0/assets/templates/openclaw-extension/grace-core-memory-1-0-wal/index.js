import { promises as fs } from 'node:fs';
import path from 'node:path';

const DEFAULT_WORKSPACE = process.env.GRACE_WORKSPACE || process.cwd();
const SESSION_DIR = '.session_states';
const PENDING_FILES = ['.pending-from-cron.json', '.pending-task-recovery.json'];

function nowIso() {
  return new Date().toISOString();
}

function sanitizeSessionKey(key) {
  return String(key || 'unknown').replace(/[^a-zA-Z0-9._-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 120) || 'unknown';
}

function getSessionKey(event, ctx) {
  return event?.context?.sessionKey || event?.sessionKey || ctx?.sessionKey || 'unknown';
}

function extractText(content) {
  if (content == null) return '';
  if (typeof content === 'string') return content;
  if (Array.isArray(content)) return content.map((item) => extractText(item?.text ?? item)).join('\n');
  if (typeof content === 'object' && typeof content.text === 'string') return content.text;
  if (typeof content === 'object' && content.content) return extractText(content.content);
  return String(content);
}

async function ensureDir(dir) {
  await fs.mkdir(dir, { recursive: true });
}

async function readText(filePath) {
  try {
    return await fs.readFile(filePath, 'utf-8');
  } catch {
    return '';
  }
}

async function sessionFilePath(workspace, sessionKey) {
  const dir = path.join(workspace, SESSION_DIR);
  await ensureDir(dir);
  return path.join(dir, `${sanitizeSessionKey(sessionKey)}.md`);
}

async function appendWal(workspace, sessionKey, heading, text) {
  if (!text || !text.trim()) return false;
  const filePath = await sessionFilePath(workspace, sessionKey);
  let existing = await readText(filePath);
  if (!existing) existing = `# Session State — ${sessionKey}\n\n`;
  const payload = JSON.stringify([{ type: 'text', text }]);
  const block = `\n## ${heading} [${nowIso()}]\n${payload}\n`;
  await fs.writeFile(filePath, existing + block, 'utf-8');
  return true;
}

async function getRecentWal(workspace, sessionKey, maxChars = 1600) {
  const filePath = await sessionFilePath(workspace, sessionKey);
  const text = await readText(filePath);
  if (!text) return '';
  return text.slice(-maxChars).trim();
}

async function loadPendingTask(workspace) {
  for (const name of PENDING_FILES) {
    const filePath = path.join(workspace, name);
    try {
      const raw = await fs.readFile(filePath, 'utf-8');
      let parsed;
      try {
        parsed = JSON.parse(raw);
      } catch {
        parsed = { pendingTask: raw };
      }
      await fs.unlink(filePath).catch(() => {});
      const task = parsed?.pendingTask || parsed?.task || parsed?.message || raw;
      const interruptedAt = parsed?.interruptedAt || parsed?.timestamp || '';
      return { task: String(task || '').trim(), interruptedAt: String(interruptedAt || '').trim() };
    } catch {}
  }
  return null;
}

export default function register(api) {
  api.on('before_prompt_build', async (event, ctx) => {
    const workspace = ctx?.workspaceDir || DEFAULT_WORKSPACE;
    const sessionKey = getSessionKey(event, ctx);
    const messages = event?.messages || [];
    const userMessages = messages.filter((m) => m.role === 'user');
    const lastUser = userMessages[userMessages.length - 1];
    const lastUserText = extractText(lastUser?.content);

    const prependParts = [];
    const recentWal = await getRecentWal(workspace, sessionKey);
    if (recentWal) prependParts.push(`[RECENT WAL]\n${recentWal}`);

    const pending = await loadPendingTask(workspace);
    if (pending?.task) {
      prependParts.push(`[PENDING TASK]\n${pending.task}${pending.interruptedAt ? `\nInterrupted at: ${pending.interruptedAt}` : ''}`);
    }

    if (lastUserText && lastUserText.trim()) {
      await appendWal(workspace, sessionKey, 'User Input', lastUserText.trim());
    }

    if (prependParts.length > 0) {
      return { prependSystemContext: `\n\n=== GRACE CORE MEMORY 1.0 ===\n${prependParts.join('\n\n')}\n=== END GRACE CORE MEMORY 1.0 ===\n\n` };
    }
    return {};
  }, { priority: 1 });

  api.on('agent_end', async (event, ctx) => {
    const workspace = ctx?.workspaceDir || DEFAULT_WORKSPACE;
    const sessionKey = getSessionKey(event, ctx);
    const messages = event?.messages || [];
    const assistantMessages = messages.filter((m) => m.role === 'assistant');
    const lastAssistant = assistantMessages[assistantMessages.length - 1];
    const text = extractText(lastAssistant?.content).trim();
    if (!text || text.includes('NO_REPLY')) return;
    await appendWal(workspace, sessionKey, 'Agent Response', text);
  }, { priority: 1 });
}
