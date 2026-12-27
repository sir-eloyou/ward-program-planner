let bikolLegacyIndex;const hymnPageSize=20;function hymnMatches(query,language,localOnly){if(!query)return [];if(!bikolLegacyIndex)bikolLegacyIndex=ma.map(entry=>({entry,titles:entry.map(edition=>edition?wa(edition[1]):"")}));const rank=entry=>entry[language]?.[0]===query?0:entry[0]?.[0]===query?1:entry[language]?2:3;return bikolLegacyIndex.filter(({entry,titles})=>(!localOnly||entry[language])&&entry.some((edition,index)=>edition&&(((index===language||index===0)&&edition[0].startsWith(query))||titles[index].includes(query)))).map(({entry})=>entry).sort((a,b)=>rank(a)-rank(b)||Number((a[language]||a[0])[0])-Number((b[language]||b[0])[0]));}
  function ga({ i: e, l: t, save: n, t: r }) {
    const selectedLanguage=t;
    t=t===3?0:t;
    const [showBikol,setShowBikol]=Ca.useState(selectedLanguage===3||e.hymnEdition===3);
    const [bikolQuery,setBikolQuery]=Ca.useState("");
    const [bikolPage,setBikolPage]=Ca.useState(0);
    let [i, a] = Ca.useState(``),
      [s, c] = Ca.useState(!1),
      [page, setPage] = Ca.useState(0),
      deferredQuery=Ca.useDeferredValue(i),
      o = wa(deferredQuery).replace(/^#/, ``),
      waiting = i !== deferredQuery,
      l = Ca.useMemo(()=>hymnMatches(o,t,s),[o,t,s]),
      pages = Math.max(1,Math.ceil(l.length/hymnPageSize)),
      currentPage = Math.min(page,pages-1),
      visible = l.slice(currentPage*hymnPageSize,(currentPage+1)*hymnPageSize);
    let d = ma.find((t) =>
        t.some((t, n) => t && t[0] === e.num[n] && t[1] === e.text[n]),
      ),
      f = ee(e, selectedLanguage);
    function p(e) {
      return W.jsx(`span`, {
        className: `editions`,
        children: e.map((e, t) =>
          W.jsxs(
            `span`,
            {
              className: e ? `` : `absent`,
              children: [D[t], ` `, e ? `#` + e[0] : `—`],
            },
            t,
          ),
        ),
      });
    }
    const chosen=bikolEntry(e);
    const results=bikolSearch(bikolQuery);
    const bikolPages=Math.max(1,Math.ceil(results.length/15));
    const pageIndex=Math.min(bikolPage,bikolPages-1);
    const browseTabs=W.jsxs("div",{className:"tabs",children:[
      W.jsx("button",{className:!showBikol?"on":"",onClick:()=>setShowBikol(false),children:"English / Tagalog / Cebuano hymns"}),
      W.jsx("button",{className:showBikol?"on":"",onClick:()=>setShowBikol(true),children:"Browse Bikol hymns"})
    ]});
    const useBikol=chosen&&W.jsx("button",{className:e.hymnEdition===3?"on":"outline",onClick:()=>{e.hymnEdition=3;e.stale=e.script.map(Boolean);n()},children:"Use selected Bikol hymn"});
    if(showBikol)return W.jsxs("div",{className:"lookup",children:[
      browseTabs,
      W.jsx("strong",{children:bikolManifest.title+" · 45 official entries"}),
      W.jsx("a",{className:"link",href:bikolManifest.source,target:"_blank",rel:"noopener noreferrer",children:"Official Bikol hymnal source"}),
      W.jsxs("label",{children:["Search Bikol hymns by number or title",W.jsx("input",{type:"search",value:bikolQuery,onChange:(event)=>{setBikolQuery(event.target.value);setBikolPage(0)}})]}),
      W.jsx("small",{children:"Selected output edition: "+(f.edition||"Not set")}),
      chosen&&W.jsxs("div",{children:[W.jsx("strong",{children:"#"+chosen.number+" · "+chosen.title}),W.jsx("a",{className:"link",href:chosen.source,target:"_blank",rel:"noopener noreferrer",children:"Official selected hymn source"}),useBikol]}),
      W.jsx("button",{className:e.hymnEdition==null?"on":"outline",onClick:()=>{delete e.hymnEdition;e.stale=e.script.map(Boolean);n()},children:"Match program language"}),
      W.jsx("small",{children:"Hymn edition is independent of program language. Existing saved hymn details are not overwritten."}),
      W.jsx("small",{children:"Matches: "+results.length+" · Page "+(pageIndex+1)+"/"+bikolPages}),
      !results.length&&W.jsx("small",{children:"No verified Bikol edition match. Keep the original hymn or choose another."}),
      ...results.slice(pageIndex*15,(pageIndex+1)*15).map(entry=>W.jsxs("div",{children:[
        W.jsxs("button",{className:"hymnResult",onClick:async()=>{if(hasHymn(e)&&chosen?.id!==entry.id&&!(await confirm("Use this Bikol hymn? Existing other-edition details are kept.")))return;selectBikol(e,entry);n()},children:[W.jsx("strong",{children:"#"+entry.number+" "+entry.title}),W.jsx("small",{children:bikolManifest.categoryLabels[entry.category]+" · Bikol"})]}),
        W.jsx("a",{className:"link",href:entry.source,target:"_blank",rel:"noopener noreferrer",children:"Official source"})
      ]},entry.id)),
      W.jsxs("div",{className:"buttons",children:[W.jsx("button",{disabled:pageIndex===0,onClick:()=>setBikolPage(pageIndex-1),children:"Previous page"}),W.jsx("button",{disabled:pageIndex+1>=bikolPages,onClick:()=>setBikolPage(pageIndex+1),children:"Next page"})]})
    ]});
    return W.jsxs(`div`, {
      className: `lookup`,
      children: [
        browseTabs,
        useBikol,
        W.jsxs(`label`, {
          children: [
            r(
              `Search hymns by number or title|Hanapin ang himno sa numero o pamagat|Pangitaa ang himno pinaagi sa numero o titulo`,
            ),
            W.jsx(`input`, {
              type: `search`,
              value: i,
              onChange: (e) => {a(e.target.value);setPage(0);},
            }),
          ],
        }),
        d && p(d),
        W.jsx('small', {children:r('Hymn edition for all outputs|Edisyon ng himno sa lahat ng output|Edisyon sa himno sa tanang output')}),
        W.jsxs('div', {className:'tabs',children:[
          W.jsx('button',{className:e.hymnEdition == null ? 'on' : '',onClick:()=>{delete e.hymnEdition;e.stale=e.script.map(Boolean);n();},children:r('Match program language|Itugma sa wika ng programa|Ipares sa pinulongan sa programa')}),
          ...D.slice(0,3).map((language,edition)=>W.jsx('button',{className:e.hymnEdition===edition?'on':'',onClick:()=>{e.hymnEdition=edition;e.stale=e.script.map(Boolean);n();},children:r('Use|Gamitin ang|Gamita ang')+' '+language},'hymn-edition-'+edition))
        ]}),
        W.jsx('small',{children:r('Selected output edition|Napiling edisyon ng output|Napiling edisyon sa output')+': '+(f.edition||r('Not set|Hindi pa napili|Wala pa mapili'))}),

        f.fallback &&
          W.jsxs(`strong`, {
            children: [
              D[t],
              ` ·`,
              ` `,
              r(
                `No local entry. Showing|Walang lokal na entry. Ipinapakita ang|Walay lokal nga entry. Gipakita ang`,
              ),
              ` `,
              f.fallback,
              ` `,
              f.number && `#` + f.number,
              ` `,
              f.title,
            ],
          }),
        (o || d) &&
          W.jsx(`small`, {
            children: r(
              `— Not listed in this edition|— Wala sa listahan ng edisyong ito|— Wala sa lista niini nga edisyon`,
            ),
          }),
        o &&
          W.jsxs(`label`, {
            children: [
              W.jsx(`input`, {
                type: `checkbox`,
                checked: s,
                onChange: (e) => {c(e.target.checked);setPage(0);},
              }),
              ` `,
              D[t],
              ` `,
              r(`only|lamang|lamang`),
            ],
          }),
        waiting && W.jsx(`small`, { children:r(`Searching…|Naghahanap…|Nangita…`) }),
        o && !waiting &&
          W.jsxs(`div`, {
            className: `results`,
            children: [
              l.length>0 && W.jsx(`small`, {children: r(`Matches|Mga resulta|Mga resulta`) + ': ' + l.length + ' · ' + r(`Page|Pahina|Panid`) + ' ' + (currentPage+1) + '/' + pages}),
              !l.length &&
                r(
                  `No match. Enter manually below.|Walang resulta. I-type sa ibaba.|Walay resulta. Isulat sa ubos.`,
                ),
              visible.map((i) =>
                W.jsxs(
                  `button`,
                  {
                    className: `hymnResult`,
                    onClick: async () => {
                      (!hasHymn(e) ||
                        (await confirm(
                          r(
                            `Replace hymn details in all languages?|Palitan ang himno sa lahat ng wika?|Ilisan ang himno sa tanang pinulongan?`,
                          ),
                        ))) &&
                        ((e.num = i.map((e) => e?.[0] || ``)),
                        (e.text = i.map((e) => e?.[1] || ``)),
                        (e.hymnEdition = i[t] ? t : i.findIndex(Boolean)),
                        (e.stale = e.script.map(Boolean)),
                        a(``),
                        setPage(0),
                        n());
                    },
                    children: [
                      W.jsxs(`span`, {
                        children: [
                          W.jsxs(`b`, { children: [`#`, (i[t] || i[0])[0]] }),
                          ` `,
                          (i[t] || i[0])[1],
                          ` `,
                          !i[t] && `(English)`,
                        ],
                      }),
                      t !== 0 &&
                        i[t] &&
                        W.jsx(`span`, {
                          className: `originalTitle`,
                          children: i[0][1],
                        }),
                      p(i),
                    ],
                  },
                  i[0][0],
                ),
              ),
              pages>1 && W.jsxs(`div`,{className:`buttons`,children:[
                W.jsx(`button`,{className:`outline`,disabled:currentPage===0,onClick:()=>setPage(Math.max(0,currentPage-1)),children:r(`Previous page|Nakaraang pahina|Miaging panid`)}),
                W.jsx(`button`,{className:`outline`,disabled:currentPage>=pages-1,onClick:()=>setPage(Math.min(pages-1,currentPage+1)),children:r(`Next page|Susunod na pahina|Sunod nga panid`)}),
              ]}),
            ],
          }),
      ],
    });
  }