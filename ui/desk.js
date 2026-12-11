'use strict';

const el = id => document.getElementById(id);
const collections = {
  Python: {icon:'python', topics:[['What is pandas?','What is pandas?'],['Read a CSV','How do I load a CSV into a pandas DataFrame?'],['Missing data','How can I drop rows with missing values in a pandas DataFrame?'],['Adjacent pairs','What does itertools.pairwise return?']]},
  'C++': {icon:'cplusplus', topics:[['Vector capacity','What does vector::capacity return?'],['Ordered keys','How does std::map order its keys?'],['Lambdas','What is a lambda expression in C++?']]},
  'C#': {icon:'csharp', topics:[['Nullable values','What is the default value of a nullable value type?'],['Tuples','What is a value tuple in C#?'],['Null coalescing','What does the null-coalescing operator do?']]},
  Java: {icon:'java', topics:[['ArrayList elements','Does ArrayList permit null elements?'],['ArrayDeque elements','Does ArrayDeque permit null elements?'],['Local dates','What does java.time.LocalDate represent?']]},
  JavaScript: {icon:'javascript', topics:[['Map an array','What does Array.prototype.map return?'],['Filter an array','What does Array.prototype.filter return?'],['Closures','What is a closure in JavaScript?']]},
  TypeScript: {icon:'typescript', topics:[['Object keys','What does the keyof operator produce for an object type?'],['Union types','What is a union type in TypeScript?'],['Partial types','What does the Partial utility type do?']]}
};
let active = 'Python';
let previous = '';
let busy = false;
const number = new Intl.NumberFormat('en-US');
const documentCounts = new Map();

function node(tag, text, className) {
  const element = document.createElement(tag);
  if (text !== undefined) element.textContent = text;
  if (className) element.className = className;
  return element;
}

function languageIcon(language) {
  const image = document.createElement('img');
  image.src = '/ui/' + collections[language].icon + '.svg';
  image.alt = '';
  return image;
}

function announce(message, error=false) {
  el('status').textContent = message;
  el('status').classList.toggle('error', error);
}

function chooseLanguage(language) {
  active = language;
  previous = '';
  el('follow').checked = false;
  el('followBox').hidden = true;
  el('ask-title').textContent = 'Ask about ' + language;
  el('question').placeholder = collections[language].topics[0][1];
  el('samples').replaceChildren(...collections[language].topics.map(([label, question]) => {
    const button = node('button', label, 'sample');
    button.type = 'button';
    button.title = question;
    button.onclick = () => { el('question').value = question; el('question').focus(); };
    return button;
  }));
  announce('');
}

for (const language of Object.keys(collections)) {
  const label = node('label', undefined, 'choice');
  const radio = node('input');
  radio.type = 'radio';
  radio.name = 'language';
  radio.value = language;
  radio.checked = language === active;
  radio.onchange = () => { if (radio.checked) chooseLanguage(language); };
  const tile = node('span', undefined, 'tile');
  const name = node('span');
  const count = node('small', 'Collection');
  documentCounts.set(language, count);
  name.append(node('strong', language), count);
  tile.append(languageIcon(language), name);
  label.append(radio, tile);
  el('languages').append(label);
}
chooseLanguage(active);

async function loadIndex() {
  try {
    const response = await fetch('/api/info');
    if (!response.ok) throw Error();
    const info = await response.json();
    for (const [language, count] of documentCounts) {
      count.textContent = number.format(info.languages[language].documents) + ' docs';
    }
    for (const [value, label] of [[info.documents, 'documents'], [info.passages, 'passages']]) {
      const metric = node('span');
      metric.append(node('strong', number.format(value)), document.createTextNode(' ' + label));
      el('counts').append(metric);
    }
    el('health').className = 'health ready';
    el('health').lastElementChild.textContent = 'Index ready';
  } catch {
    el('health').className = 'health error';
    el('health').lastElementChild.textContent = 'Index unavailable';
  }
}
loadIndex();

function setBusy(value) {
  busy = value;
  el('form').classList.toggle('busy', value);
  el('form').setAttribute('aria-busy', String(value));
  el('send-label').textContent = value ? 'Reading sources' : 'Ask question';
  el('send').disabled = el('languages').disabled = el('reset').disabled = value;
  for (const button of el('samples').children) button.disabled = value;
}

function addAnswer(question, result) {
  const entry = node('article', undefined, 'entry');
  const info = node('div', undefined, 'entry-info');
  info.append(languageIcon(result.language), node('span', result.language));
  entry.append(info, node('h3', question), node('p', result.answer, 'answer'));
  const model = result.generated ? 'Qwen2.5-1.5B-Instruct' : 'Below retrieval threshold';
  entry.append(node('p', model + '  ·  ' + result.seconds + ' s', 'meta'));
  const details = node('details', undefined, 'sources');
  details.append(node('summary', 'Retrieved passages (' + result.sources.length + ')'));
  result.sources.forEach((source, index) => {
    const article = node('div', undefined, 'source');
    article.append(node('strong', '[' + (index+1) + '] ' + source.module + ' / ' + source.anchor),
                   node('pre', source.text));
    const link = node('a', 'Open source ↗');
    link.href = source.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    article.append(link, node('span', 'Cosine similarity ' + source.cosine.toFixed(3), 'meta'));
    details.append(article);
  });
  entry.append(details);
  el('history').prepend(entry);
  el('answers').hidden = false;
  el('followBox').hidden = false;
  el('follow').checked = false;
  previous = question;
  if (el('question').value.trim() === question) el('question').value = '';
  entry.scrollIntoView({block:'nearest'});
}

el('form').onsubmit = async event => {
  event.preventDefault();
  const question = el('question').value.trim();
  if (!question || busy) return;
  setBusy(true);
  announce('Searching the ' + active + ' collection…');
  try {
    const response = await fetch('/api/ask', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body:JSON.stringify({language:active, question, previous:el('follow').checked ? previous : ''})
    });
    const result = await response.json();
    if (!response.ok) throw Error(result.error || 'The request failed.');
    addAnswer(question, result);
    announce('Answer ready.');
  } catch (error) {
    announce(error.message || 'Could not reach the reference desk. Please retry.', true);
  } finally {
    setBusy(false);
  }
};
el('question').onkeydown = event => {
  if (event.key === 'Enter' && !event.shiftKey && !event.isComposing) {
    event.preventDefault();
    if (!busy) el('form').requestSubmit();
  }
};
el('reset').onclick = () => {
  previous = '';
  el('history').replaceChildren();
  el('answers').hidden = el('followBox').hidden = true;
  el('follow').checked = false;
  announce('');
  el('question').focus();
};
