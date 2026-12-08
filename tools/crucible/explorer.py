"""Derived search, map library and typed relationships for Sigil Crucible.

AGPLv3; see LICENSE/LICENSE_INDEX.md. Text/AST only; no project code execution,
persistent index, registry ownership, execution authority or proof verdicts.
"""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import PurePosixPath
import posixpath
import re
from urllib.parse import unquote, urlsplit

from tools.crucible.navigation import NavigationError, links, without_fences


def organize_documents(documents, reader):
    """Navigation classes only; owners and dated statements retain authority."""
    generated = set()
    owner = reader.cache.get('docs/PROJECT_CONTROL_SURFACE.md', '')
    region = owner.split('## Generated Surfaces', 1)[-1].split('\n## ', 1)[0]
    generated.update(re.findall(r'`([^`]+\.md)`', region))
    for row in documents:
        name = row['id']
        row['navigation_class'] = ('Generated' if name in generated else 'Archived proposal' if '/archive/' in name
                                   else 'Proposal' if '/proposals/' in name else 'History' if name in {
                                       'CHANGELOG.md', 'docs/roadmap/ACCEPTANCE_HISTORY.md', 'docs/roadmap/PHASE_LEDGER.md'}
                                   else 'Owner surface' if row.get('ownership') == 'Mapped owner' else 'Supporting document')
        visible = without_fences(reader.cache.get(name, ''))
        row['map_sections'] = [{'title': match[2], 'line': number}
                              for number, line in enumerate(visible.splitlines(), 1)
                              if (match := re.match(r'^(#{1,6})\s+(.+)', line))
                              and re.search(r'map|align|inventor|architecture|dependenc|boundar|traceab', match[2], re.I)]
        row['in_map_library'] = bool(row['map_sections'] or re.search(
            r'map|align|inventor|architecture|THREAT_MODEL|PROJECT_CONTROL_SURFACE', name, re.I))
        row['classification_scope'] = 'Derived navigation label; not a lifecycle disposition or completeness claim'


class Explorer:
    MAX_FILES = 400
    MAX_BYTES = 32 * 1024 * 1024
    MAX_RESULTS = 100

    def __init__(self, rows):
        self.rows = {row['id']: row for row in rows}
        self.sources = {}
        self.edges = []
        self.errors = []
        self.total_bytes = 0
        self._edge_keys = set()

    def add(self, identity, path, area, text, sha256):
        if identity not in self.rows or identity in self.sources:
            return
        size = len(text.encode('utf-8'))
        if len(self.sources) >= self.MAX_FILES or self.total_bytes + size > self.MAX_BYTES:
            self.errors.append({'id': identity, 'reason': 'Search selection cap reached; source omitted'})
            return
        self.total_bytes += size
        self.sources[identity] = {'id': identity, 'path': path, 'area': area,
                                  'text': text, 'lines': text.splitlines(), 'sha256': sha256}

    def edge(self, source, target, kind, **detail):
        key = (source, target, kind, json.dumps(detail, sort_keys=True))
        if source in self.rows and target in self.rows and key not in self._edge_keys:
            if len(self.edges) >= 20000:
                raise NavigationError('Relationship selection exceeds 20000 edges')
            self._edge_keys.add(key)
            self.edges.append({'from': source, 'to': target, 'kind': kind, **detail})

    def relationships(self, data):
        paths = {s['path']: identity for identity, s in self.sources.items() if s['area'] not in {'method', 'evidence'}}
        modules, aliases = {}, {}
        for path, identity in paths.items():
            if not path.endswith('.py'):
                continue
            parts = PurePosixPath(path).with_suffix('').parts
            if parts[0] == 'src': parts = parts[1:]
            module = '.'.join(parts[:-1] if parts[-1] == '__init__' else parts)
            modules[module] = identity
            if parts[-1] != '__init__':
                aliases.setdefault(parts[-1], []).append(identity)
        modules.update({alias: ids[0] for alias, ids in aliases.items() if len(ids) == 1 and alias not in modules})
        for identity, source in self.sources.items():
            if source['area'] in {'method', 'evidence'}:
                continue
            if source['path'].endswith('.py'):
                try:
                    tree = ast.parse(source['text'], filename=source['path'])
                    canonical = next((m for m, i in modules.items() if i == identity and '.' in m), '')
                    package = canonical if source['path'].endswith('/__init__.py') else canonical.rpartition('.')[0]
                    for node in ast.walk(tree):
                        if isinstance(node, ast.Import):
                            targets = [alias.name for alias in node.names]
                        elif isinstance(node, ast.ImportFrom):
                            base = node.module or ''
                            if node.level:
                                parts = package.split('.') if package else []
                                if node.level > len(parts): continue
                                base = '.'.join(parts[:len(parts)-node.level+1] + ([base] if base else []))
                            targets = [base, *(base+'.'+alias.name for alias in node.names)]
                        else:
                            continue
                        for target in targets:
                            if target in modules:
                                self.edge(identity, modules[target], 'static import', line=node.lineno, module=target)
                except SyntaxError as exc:
                    self.errors.append({'id': identity, 'reason': str(exc)})
            for number, line in enumerate(source['lines'], 1):
                for section in set(re.findall(r'§([0-7])(?:\.\d+)*', line)):
                    self.edge(identity, 'pact:S'+section, 'source Pact citation', line=number)
            if source['path'].endswith('.md'):
                for number, line in enumerate(without_fences(source['text']).splitlines(), 1):
                    for citation in re.findall(r'`([^`]+)`', line):
                        target = citation.split('#', 1)[0]
                        if target in paths:
                            self.edge(identity, paths[target], 'document path citation', line=number)
                    for destination in links(line):
                        parsed = urlsplit(destination)
                        if parsed.scheme or parsed.netloc: continue
                        path = posixpath.normpath(posixpath.join(posixpath.dirname(source['path']), unquote(parsed.path))) if parsed.path else source['path']
                        if path in paths:
                            self.edge(identity, paths[path], 'document link', line=number, anchor=parsed.fragment)
        for proof in data['tests']:
            for requirement in proof['requirements']:
                self.edge(proof['id'], requirement, 'declared requirement proof')
            for group in proof.get('pact_claims', []):
                for claim in group:
                    match = re.match(r'§([0-7])', claim)
                    if match:self.edge(proof['id'], 'pact:S'+match[1], 'declared Pact claim', claim=claim)
            if proof['file'] in paths:
                self.edge(proof['id'], paths[proof['file']], 'defined in source')
        for requirement in data['requirements']:
            file, _, anchor = requirement['owner'].partition('#')
            self.edge(requirement['id'], file, 'requirement owner', anchor=anchor)
        for task in data['tasks']:
            for requirement in data['requirements']:
                if requirement['id'].startswith(task['id']+'::'):
                    self.edge(task['id'], requirement['id'], 'task requirement namespace')
            for ref in task['references']:
                file, _, anchor = ref.partition('#')
                self.edge(task['id'], file, 'task detail link', anchor=anchor)

    def metadata(self):
        hashes = {identity: s['sha256'] for identity, s in sorted(self.sources.items())}
        return {'files': len(self.sources), 'bytes': self.total_bytes, 'edges': len(self.edges),
                'binding': hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest(),
                'areas': sorted({s['area'] for s in self.sources.values()}), 'errors': self.errors,
                'scope': 'Observed public documents, source, tests, tools, working Pact files, selected method documents and selected receipt text. Notes/private handoffs excluded. Static links/imports and declarations do not prove enforcement.',
                'limits': '400 sources / 32 MiB; 100 search hits; 20000 typed edges. No filesystem moves, persistence, execution or remote fetch.'}

    def search(self, query, area='', match='all'):
        if not isinstance(query, str) or not 2 <= len(query.strip()) <= 200 or query.count('"') % 2:
            raise NavigationError('Use 2-200 characters and close quoted phrases')
        terms = [a or b for a, b in re.findall(r'"([^"]+)"|(\S+)', query.strip())]
        if not terms or len(terms) > 8 or match not in {'all', 'any'} or area not in {'', *self.metadata()['areas']}:
            raise NavigationError('Use up to eight literal terms and a listed source area')
        terms = [term.casefold() for term in terms]
        hits, total = [], 0
        for identity, source in sorted(self.sources.items(), key=lambda item: item[1]['path']):
            if area and source['area'] != area: continue
            for number, line in enumerate(source['lines'], 1):
                lowered = line.casefold()
                matches = [term in lowered for term in terms]
                if not (all(matches) if match == 'all' else any(matches)):continue
                total += 1
                if len(hits) >= self.MAX_RESULTS:continue
                start = max(0, min(lowered.find(t) for t in terms if t in lowered)-120)
                hits.append({'id':identity, 'path':source['path'], 'area':source['area'], 'line':number,
                             'snippet':line[start:start+420], 'sha256':source['sha256']})
        return {'query':query, 'match':match, 'total_hits':total, 'truncated':total>len(hits),
                'hits':hits, 'index':self.metadata(), 'semantics':'Literal case-insensitive matches on one line; quoted phrases stay together. No regex or file writes.'}

    def context(self, identity):
        if identity not in self.rows:raise NavigationError('Unknown observed identity')
        row = self.rows[identity]
        focus = {identity}
        if row.get('category') == 'tests':
            focus.update(e['to'] for e in self.edges if e['from']==identity and e['kind']=='defined in source')
        edges = [e for e in self.edges if e['from'] in focus or e['to'] in focus]
        neighbors = {e['from'] for e in edges[:160]} | {e['to'] for e in edges[:160]}
        keys = ('id','title','path','category','state','evidence','owner','source','statement','next_action',
                'working_source_sha256','sha256','fingerprint','registration','invocation','effects')
        records = [{k:self.rows[i][k] for k in keys if k in self.rows[i]} for i in sorted(neighbors|focus)]
        needles = [identity, row.get('path',''), row.get('file',''), row.get('name','')]
        mentions = []
        for source in self.sources.values():
            if source['area'] != 'evidence':continue
            needle = next((n for n in needles if len(n)>=5 and n in source['text']), None)
            if needle:mentions.append({'id':source['id'],'path':source['path'],'sha256':source['sha256'],'literal_mention':needle})
        return {'schema_version':1,'name':'Sigil Crucible context packet','focus':identity,
                'record':{k:row[k] for k in keys if k in row}, 'relationships':edges[:160],
                'relationship_count':len(edges),'truncated':len(edges)>160,'records':records,
                'receipt_text_mentions':mentions[:10],'receipt_mention_count':len(mentions),
                'index':self.metadata(),'notes_included':False,
                'scope':'Direct declared edges and static source observations. Imports are file relationships, not proof coverage or complete mediation. Receipt mentions are search aids, not associated passing results. No authority or acceptance is inferred.'}
