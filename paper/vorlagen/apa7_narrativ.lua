--[[
apa7_narrativ.lua – läuft NACH --citeproc.

Problem: apa.csl setzt zwischen die letzten beiden Autorennamen immer "&".
APA 7 verlangt "&" aber nur in Klammerzitaten; im Fließtext (narrativ)
heißt es "and" (englisch) bzw. "und" (deutsch):
   richtig:  Lindell and Perry (2012) zeigten …   /  (Lindell & Perry, 2012)
   falsch:   Lindell & Perry (2012) zeigten …
Quelle: https://apastyle.apa.org/style-grammar-guidelines/citations/basic-principles/author-date

Lösung: In jedem narrativen Zitat (@schlüssel ohne eckige Klammern; pandoc
nennt das citationMode "AuthorInText") wird das "&" vor der Jahreszahl durch
"and"/"und" ersetzt. Klammerzitate bleiben unverändert.

Aufruf:  pandoc … --lua-filter apa7.lua --citeproc --lua-filter apa7_narrativ.lua
--]]

local wort = "and"

function Meta(m)
  local lang = m.lang and pandoc.utils.stringify(m.lang) or "en"
  if lang:sub(1, 2) == "de" then wort = "und" end
end

function Cite(c)
  if c.citations[1].mode ~= "AuthorInText" then return nil end
  -- Nur bis zur öffnenden Klammer der Jahreszahl ersetzen, damit ein "&"
  -- in einem Titel o. Ä. nie angefasst wird.
  local vor_klammer = true
  c.content = c.content:walk{
    Str = function(s)
      if s.text:find("%(") then vor_klammer = false end
      if vor_klammer and s.text == "&" then return pandoc.Str(wort) end
    end,
  }
  return c
end

-- Meta muss vor Cite laufen → zwei Durchgänge
return { { Meta = Meta }, { Cite = Cite } }
