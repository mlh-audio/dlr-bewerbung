--[[
apa7.lua – pandoc-Filter, der APA-7-Details umsetzt, die pandoc allein nicht kann.

Aufruf (Reihenfolge wichtig: ERST dieser Filter, DANN --citeproc):
  pandoc paper.md --lua-filter paper/vorlagen/apa7.lua --citeproc \
         --reference-doc paper/vorlagen/reference.docx -o paper.docx

Was der Filter macht (Abschnittsnummern = paper/APA7_leitfaden.md):

 1. Tabellen und Abbildungen nummerieren (Leitfaden 6.1, 6.3)
    Beschriftung im Markdown:   : Mittelwerte nach Bedingung {#tbl:mittel}
    wird in Word zu:            **Table 1**            (fett, eigene Zeile)
                                *Mittelwerte nach Bedingung*  (kursiv, Title Case)
    Bei lang: de… heißt es "Tabelle"/"Abbildung", sonst "Table"/"Figure".

 2. Querverweise: Im Text "Table @tbl:mittel" bzw. "Figure @fig:verlauf"
    schreiben; der Filter ersetzt @tbl:…/@fig:… durch die Nummer. So kann sich
    die Nummer im Text nie von der Nummer an der Tabelle unterscheiden.

 3. Überschriften Ebene 4 und 5 als "Run-in"-Überschriften (Leitfaden 3):
    #### Ebene Vier          wird zu  **Ebene Vier.** Text des nächsten Absatzes …
    ##### Ebene Fünf         wird zu  ***Ebene Fünf.*** Text des nächsten Absatzes …
    (eingerückt wie ein normaler Absatz; der Punkt wird ergänzt, falls er fehlt)

 4. Seitenumbruch vor einer Überschrift (z. B. References auf neuer Seite):
    # References {.neueseite}

 5. Kopfzellen jeder Tabelle zentriert (APA: Spaltenköpfe zentriert, auch der
    Kopf der linken "Stub"-Spalte, deren Inhalt aber linksbündig bleibt).
--]]

-- Sprache aus den Metadaten (lang: en-US / de-DE) → Bezeichnungen
local woerter = {
  en = { tab = "Table",   abb = "Figure" },
  de = { tab = "Tabelle", abb = "Abbildung" },
}
local sprache = "en"

local tab_nr, abb_nr = {}, {}   -- Bezeichner → Nummer
local tab_zaehler, abb_zaehler = 0, 0

-- Hilfsfunktion: Inlines kopieren und am Ende einen Punkt sicherstellen
local function mit_punkt(inlines)
  local kopie = inlines:clone()
  local text = pandoc.utils.stringify(kopie)
  if not text:match("[%.%?!]$") then
    kopie:insert(pandoc.Str("."))
  end
  return kopie
end

-- Inhalt einer Beschriftung (caption.long ist eine Liste von Blöcken)
-- als Inlines herausholen
local function caption_inlines(caption)
  local inl = pandoc.Inlines{}
  for _, blk in ipairs(caption.long or {}) do
    if blk.content then inl:extend(blk.content) end
  end
  return inl
end

-- Neue APA-Beschriftung: fette Nummer, Zeilenumbruch, kursiver Titel
local function apa_caption(wort, nr, titel)
  return pandoc.Blocks{ pandoc.Plain{
    pandoc.Strong{ pandoc.Str(wort), pandoc.Space(), pandoc.Str(tostring(nr)) },
    pandoc.LineBreak(),
    pandoc.Emph(titel),
  } }
end

------------------------------------------------------------------------------
-- Durchgang 1: Sprache lesen, Tabellen/Abbildungen in Reihenfolge nummerieren
------------------------------------------------------------------------------
local function durchgang1(doc)
  local lang = doc.meta.lang and pandoc.utils.stringify(doc.meta.lang) or "en"
  sprache = lang:sub(1, 2) == "de" and "de" or "en"
  local w = woerter[sprache]

  doc.blocks = doc.blocks:walk{
    Table = function(t)
      local titel = caption_inlines(t.caption)
      if #titel == 0 then return nil end      -- Tabellen ohne Titel unverändert lassen
      tab_zaehler = tab_zaehler + 1
      if t.identifier ~= "" then tab_nr[t.identifier] = tab_zaehler end
      t.caption.long = apa_caption(w.tab, tab_zaehler, titel)
      -- Kopfzellen zentrieren (Punkt 5)
      for _, zeile in ipairs(t.head.rows) do
        for _, zelle in ipairs(zeile.cells) do
          zelle.alignment = pandoc.AlignCenter
        end
      end
      return t
    end,
    Figure = function(f)
      local titel = caption_inlines(f.caption)
      if #titel == 0 then return nil end
      abb_zaehler = abb_zaehler + 1
      if f.identifier ~= "" then abb_nr[f.identifier] = abb_zaehler end
      f.caption.long = apa_caption(w.abb, abb_zaehler, titel)
      return f
    end,
  }
  return doc
end

------------------------------------------------------------------------------
-- Durchgang 2: Querverweise @tbl:… / @fig:… durch Nummern ersetzen
------------------------------------------------------------------------------
local function durchgang2(doc)
  doc.blocks = doc.blocks:walk{
    Cite = function(c)
      local id = c.citations[1].id
      local nr = tab_nr[id] or abb_nr[id]
      if id:match("^tbl:") or id:match("^fig:") then
        if not nr then
          io.stderr:write("[apa7.lua] Unbekannter Verweis: @" .. id .. "\n")
          return pandoc.Strong{ pandoc.Str("??" .. id) }
        end
        return pandoc.Str(tostring(nr))
      end
    end,
  }
  return doc
end

------------------------------------------------------------------------------
-- Durchgang 3: Überschriften Ebene 4/5 einlaufen lassen; Seitenumbrüche
------------------------------------------------------------------------------
local function xml_escape(s)
  return (s:gsub("&", "&amp;"):gsub("<", "&lt;"):gsub(">", "&gt;"))
end

local function durchgang3(doc)
  local neu = pandoc.Blocks{}
  local i = 1
  local b = doc.blocks
  while i <= #b do
    local blk = b[i]
    if blk.t == "Header" and (blk.level == 4 or blk.level == 5) then
      local titel = mit_punkt(blk.content)
      local kopf = blk.level == 4 and pandoc.Strong(titel) or pandoc.Strong{ pandoc.Emph(titel) }
      local naechster = b[i + 1]
      if naechster and naechster.t == "Para" then
        local inl = pandoc.Inlines{ kopf, pandoc.Space() }
        inl:extend(naechster.content)
        neu:insert(pandoc.Para(inl))
        i = i + 2
      else
        neu:insert(pandoc.Para{ kopf })
        i = i + 1
      end
    elseif blk.t == "Header" and blk.classes:includes("neueseite") then
      -- Überschrift als rohes Word-XML mit "Seitenumbruch davor"
      local stil = "Heading" .. blk.level
      local text = xml_escape(pandoc.utils.stringify(blk.content))
      neu:insert(pandoc.RawBlock("openxml",
        '<w:p><w:pPr><w:pStyle w:val="' .. stil .. '"/><w:pageBreakBefore/></w:pPr>' ..
        '<w:r><w:t xml:space="preserve">' .. text .. '</w:t></w:r></w:p>'))
      i = i + 1
    else
      neu:insert(blk)
      i = i + 1
    end
  end
  doc.blocks = neu
  return doc
end

return {
  { Pandoc = durchgang1 },
  { Pandoc = durchgang2 },
  { Pandoc = durchgang3 },
}
