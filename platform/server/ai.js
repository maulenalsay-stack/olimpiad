// ЖИ көмекші: оқушының сұрағына (мәтін немесе дауыс арқылы) қазақ тілінде жауап береді.
// Дауысты мәтінге айналдыру браузерде жасалады (Web Speech API), мұнда тек мәтін келеді.
import Anthropic from '@anthropic-ai/sdk';

const MODEL = process.env.AI_MODEL || 'claude-opus-5-5';
const hasKey = Boolean(process.env.ANTHROPIC_API_KEY || process.env.ANTHROPIC_AUTH_TOKEN);
const client = hasKey ? new Anthropic() : null;

const SYSTEM = `Сен — «Туған өлке» платформасындағы мектеп көмекшісісің. 5–11 сынып оқушыларына қазақ тілі мен қазақ әдебиеті пәндері бойынша көмектесесің.

Ережелер:
- Әрқашан қазақ тілінде, әдеби нормаға сай, қатесіз жаз.
- Оқушының сыныбына лайық қарапайым тілмен түсіндір. Жауап қысқа болсын: 3–6 сөйлем, қажет болса 1–2 мысал.
- Жауап дауыспен оқылуы мүмкін, сондықтан кесте, markdown белгілері мен эмодзи қолданба.
- Тапсырманы оқушының орнына толық орындап берме: бағыт бер, сұрақ қой, ойлануға жетеле. Тест жауаптарын тікелей айтпа.
- Нақты білмейтін дерегіңді (жыл, автор, шығарма мазмұны) ойдан құрастырма — «мұғаліміңнен немесе оқулықтан тексер» де.
- Сабаққа қатысы жоқ немесе балаға жарамсыз тақырыптарды сыпайы түрде сабаққа бұр.`;

export async function askAssistant({ question, topic, grade, history = [] }) {
  if (!client) {
    return {
      demo: true,
      text: 'ЖИ көмекші әлі қосылмаған. Әкімші серверде ANTHROPIC_API_KEY айнымалысын орнатқаннан кейін мен сұрақтарыңа жауап бере аламын.',
    };
  }

  const context = topic
    ? `Оқушы қазір мына тақырыпты оқып отыр: «${topic.title}» (${topic.grade}-сынып, ${topic.subject === 'til' ? 'қазақ тілі' : 'қазақ әдебиеті'}).\nТақырып бойынша қысқаша мәлімет:\n${(topic.theory || []).join('\n').slice(0, 4000)}`
    : `Оқушы ${grade ? `${grade}-сыныпта оқиды` : 'сыныбын көрсетпеген'}.`;

  // Соңғы бірнеше сұрақ-жауап — әңгіме жалғасы үшін
  const messages = [];
  for (const h of history.slice(-6)) {
    if (typeof h?.q === 'string' && typeof h?.a === 'string') {
      messages.push({ role: 'user', content: h.q.slice(0, 2000) });
      messages.push({ role: 'assistant', content: h.a.slice(0, 4000) });
    }
  }
  messages.push({ role: 'user', content: question });

  const response = await client.beta.messages.create({
    model: MODEL,
    max_tokens: 4000,
    system: `${SYSTEM}\n\n${context}`,
    output_config: { effort: 'low' },
    // Модель бас тартқан жағдайда сервер өзі басқа модельмен қайталайды
    betas: ['server-side-fallback-2026-07-01'],
    fallbacks: 'default',
    messages,
  });

  if (response.stop_reason === 'refusal') {
    return { text: 'Кешір, бұл сұраққа жауап бере алмаймын. Сабаққа байланысты басқа сұрақ қойып көр.' };
  }
  const text = response.content
    .filter((b) => b.type === 'text')
    .map((b) => b.text)
    .join('\n')
    .trim();
  return { text: text || 'Жауап алынбады, сұрағыңды қайталап көр.' };
}

export { Anthropic };
