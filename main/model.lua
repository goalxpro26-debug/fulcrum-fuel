-- Fulcrum Fuel: pure game model. At a remote Ethiopian highland
-- fuel station, fixed fuel cargo sits on a long pivot deck over a
-- gorge. The player welds scrap counterweights onto the free slots
-- to cancel the cargo torque plus the wind. The build is the game:
-- choose which scrap, and where, inside the scrap budget.
--
-- All arithmetic is integer and MUST match tools/gen_levels.py
-- exactly, including the autoplay bot: recursion over bench order,
-- options unused then free slots ascending, legal placements only,
-- mission-satisfying preferred, maximise score, first wins ties.
local levels = require("main.levels")

local M = {}

local function slot_max(pos)
  local a = math.abs(pos)
  if a == 4 then return 6 end
  if a == 3 then return 8 end
  return 99
end
M.slot_max = slot_max

function M.cargo_torque(def)
  local t = 0
  for _, c in ipairs(def.cargo) do t = t + c.weight * c.pos end
  return t
end

function M.free_slots(def)
  local taken = {}
  for _, c in ipairs(def.cargo) do taken[c.pos] = true end
  for _, p in ipairs(def.blocked) do taken[p] = true end
  local out = {}
  for pos = -4, 4 do
    if not taken[pos] then out[#out + 1] = pos end
  end
  return out
end

function M.is_cargo(def, pos)
  for _, c in ipairs(def.cargo) do
    if c.pos == pos then return true end
  end
  return false
end

function M.is_blocked(def, pos)
  for _, p in ipairs(def.blocked) do
    if p == pos then return true end
  end
  return false
end

local function mission_ok(def, net, used, cost, place)
  local m = def.mission
  if m.type == "perfect" then return math.abs(net) <= m.thr end
  if m.type == "few" then return used <= m.thr end
  if m.type == "cheap" then return cost <= m.thr end
  if m.type == "noedge" then
    for _, p in ipairs(place) do
      if p ~= 0 and math.abs(p) == 4 then return false end
    end
    return true
  end
  return false
end

-- Evaluate a placement. place[i] = pos or 0 (unused).
-- Returns nil when the placement is illegal.
function M.evaluate(def, place)
  local free = {}
  for _, p in ipairs(M.free_slots(def)) do free[p] = true end
  local seen, cost, used, torque = {}, 0, 0, 0
  for i, pos in ipairs(place) do
    if pos ~= 0 then
      local piece = levels.PIECES[def.bench[i]]
      if seen[pos] or not free[pos] then return nil end
      if piece.weight > slot_max(pos) then return nil end
      seen[pos] = true
      cost = cost + piece.cost
      used = used + 1
      torque = torque + piece.weight * pos
    end
  end
  local net = M.cargo_torque(def) + def.wind + torque
  local win = math.abs(net) <= def.limit and cost <= def.budget
  local mok = win and mission_ok(def, net, used, cost, place)
  local score = 0
  if win then
    score = 700 - 8 * math.abs(net) - 15 * used - 2 * cost
      + (mok and 200 or 0)
  end
  local copy = {}
  for i, p in ipairs(place) do copy[i] = p end
  return { place = copy, net = net, cost = cost, used = used,
           win = win, mission_ok = mok, score = score }
end

-- Autoplay bot: best legal placement, mission-satisfying if possible.
function M.bot(def)
  local slots = M.free_slots(def)
  local n = #def.bench
  local place = {}
  for i = 1, n do place[i] = 0 end
  local best, bestm = nil, nil
  local function rec(i, used_slots, cost)
    if i > n then
      local e = M.evaluate(def, place)
      if not e then return end
      if not best or e.score > best.score then best = e end
      if e.mission_ok and (not bestm or e.score > bestm.score) then
        bestm = e
      end
      return
    end
    place[i] = 0
    rec(i + 1, used_slots, cost)
    local piece = levels.PIECES[def.bench[i]]
    if cost + piece.cost <= def.budget then
      for _, pos in ipairs(slots) do
        if not used_slots[pos] and piece.weight <= slot_max(pos) then
          place[i] = pos
          used_slots[pos] = true
          rec(i + 1, used_slots, cost + piece.cost)
          used_slots[pos] = nil
        end
      end
    end
    place[i] = 0
  end
  rec(1, {}, 0)
  return bestm or best
end

local MISSION_TEXT = {
  perfect = function(thr) return "Win with tilt at most " .. thr end,
  few = function(thr)
    return "Win using at most " .. thr .. " counterweights" end,
  cheap = function(thr)
    return "Win spending at most " .. thr .. " scrap" end,
  noedge = function(_)
    return "Win with no counterweight on an edge slot" end,
}

function M.mission_text(def)
  if def.mission.text and def.mission.text ~= "" then
    return def.mission.text
  end
  local f = MISSION_TEXT[def.mission.type]
  return f and f(def.mission.thr) or ""
end

-- Endless derivation (mirror of gen_levels.derive_endless): limit
-- from the best achievable |net|, mission from the first bot, so a
-- winning mission placement always exists.
local function derive_endless(def)
  local slots = M.free_slots(def)
  local n = #def.bench
  local place = {}
  for i = 1, n do place[i] = 0 end
  local best_abs = nil
  local function rec(i, used_slots, cost)
    if i > n then
      local e = M.evaluate(def, place)
      if e and e.cost <= def.budget then
        local a = math.abs(e.net)
        if not best_abs or a < best_abs then best_abs = a end
      end
      return
    end
    place[i] = 0
    rec(i + 1, used_slots, cost)
    local piece = levels.PIECES[def.bench[i]]
    if cost + piece.cost <= def.budget then
      for _, pos in ipairs(slots) do
        if not used_slots[pos] and piece.weight <= slot_max(pos) then
          place[i] = pos
          used_slots[pos] = true
          rec(i + 1, used_slots, cost + piece.cost)
          used_slots[pos] = nil
        end
      end
    end
    place[i] = 0
  end
  rec(1, {}, 0)
  def.limit = math.max(3, (best_abs or 0) + 2)
  local b0 = M.bot(def)
  local kinds = { "perfect", "few", "cheap", "noedge" }
  local kind = kinds[(def.wave - 1) % 4 + 1]
  local thr
  if kind == "perfect" then
    thr = math.max(2, math.abs(b0.net))
  elseif kind == "few" then
    thr = b0.used
  elseif kind == "cheap" then
    thr = b0.cost
  else
    local edge = false
    for _, p in ipairs(b0.place) do
      if p ~= 0 and math.abs(p) == 4 then edge = true end
    end
    if edge then
      kind = "perfect"
      thr = math.max(2, math.abs(b0.net))
    else
      thr = 0
    end
  end
  def.mission = { type = kind, thr = thr, text = "" }
  def.mission.text = M.mission_text(def)
  local b = M.bot(def)
  def.bot_score = b.score
  def.bot_net = b.net
  def.bot_cost = b.cost
  def.bot_used = b.used
  def.stars = { s2 = math.floor(b.score * 0.80 + 0.5),
                s3 = math.floor(b.score * 0.95 + 0.5) }
end

-- New state. keep_place: encoded placement (pos+5, 0 unused) from
-- TRY AGAIN / REPLAY; illegal entries are dropped (endless waves
-- change under a kept placement).
function M.new(def, keep_place)
  if def.endless then derive_endless(def) end
  local place = {}
  for i = 1, #def.bench do place[i] = 0 end
  if keep_place then
    local seen = {}
    for i = 1, #def.bench do
      local enc = keep_place[i] or 0
      if enc ~= 0 then
        local pos = enc - 5
        local piece = levels.PIECES[def.bench[i]]
        if not seen[pos] and not M.is_cargo(def, pos)
            and not M.is_blocked(def, pos)
            and piece.weight <= slot_max(pos) then
          place[i] = pos
          seen[pos] = true
        end
      end
    end
  end
  return {
    def = def,
    place = place,
    selected = 0, -- bench index selected in the tray, 0 = none
    phase = "build", -- build | launching | done
    result = nil,
    events = {},
    last_error = nil,
    launch_clock = 0,
    bot_timer = 0,
    bot_placed = false,
    over = false,
    won = false,
    stars = 0,
  }
end

function M.encode_place(place)
  local out = {}
  for i, p in ipairs(place) do out[i] = (p == 0) and 0 or (p + 5) end
  return out
end

function M.predict(m)
  return M.evaluate(m.def, m.place)
end

-- Tray tap: select / deselect a bench piece. Tapping a placed piece
-- in the tray removes it back to the bench.
function M.tap_tray(m, idx)
  if m.phase ~= "build" then return false end
  if m.place[idx] ~= 0 then
    m.place[idx] = 0
    m.selected = 0
    m.last_error = nil
    m.events[#m.events + 1] = "remove"
    return true
  end
  if m.selected == idx then
    m.selected = 0
    m.events[#m.events + 1] = "select"
  else
    m.selected = idx
    m.events[#m.events + 1] = "select"
  end
  return true
end

-- Slot tap: place the selected piece, remove a placed piece, or
-- refuse (cargo / blocked / occupied / too heavy for the slot).
function M.tap_slot(m, pos)
  if m.phase ~= "build" then return false end
  local def = m.def
  if pos == 0 then
    -- The pivot slot holds the deck pin; it cannot hold scrap
    -- (and a centre load would add no torque anyway).
    m.last_error = "pivot"
    m.events[#m.events + 1] = "refuse_pivot"
    return false, "pivot"
  end
  if M.is_cargo(def, pos) then
    m.last_error = "cargo"
    m.events[#m.events + 1] = "refuse_cargo"
    return false, "cargo"
  end
  if M.is_blocked(def, pos) then
    m.last_error = "blocked"
    m.events[#m.events + 1] = "refuse_blocked"
    return false, "blocked"
  end
  for i, p in ipairs(m.place) do
    if p == pos then
      m.place[i] = 0
      m.selected = 0
      m.last_error = nil
      m.events[#m.events + 1] = "remove"
      return true
    end
  end
  if m.selected == 0 then
    m.last_error = "noselect"
    m.events[#m.events + 1] = "refuse_noselect"
    return false, "noselect"
  end
  local piece = levels.PIECES[def.bench[m.selected]]
  if piece.weight > slot_max(pos) then
    m.last_error = "heavy"
    m.events[#m.events + 1] = "refuse_heavy"
    return false, "heavy"
  end
  m.place[m.selected] = pos
  m.selected = 0
  m.last_error = nil
  m.events[#m.events + 1] = "place"
  return true
end

function M.clear(m)
  if m.phase ~= "build" then return false end
  for i = 1, #m.place do m.place[i] = 0 end
  m.selected = 0
  m.last_error = nil
  m.events[#m.events + 1] = "clear"
  return true
end

-- Launch the deck. Refused (with event) when over budget.
function M.launch(m)
  if m.phase ~= "build" then return false end
  local e = M.predict(m)
  if e.cost > m.def.budget then
    m.last_error = "budget"
    m.events[#m.events + 1] = "refuse_budget"
    return false, "budget"
  end
  m.result = e
  m.phase = "launching"
  m.launch_clock = 0
  m.events[#m.events + 1] = "launch"
  return true
end

function M.stars_for(m, score)
  if score >= m.def.stars.s3 then return 3 end
  if score >= m.def.stars.s2 then return 2 end
  return 1
end

-- Advance. dt is wall-clock seconds from the GUI. Autoplay: bot
-- places its best build, waits a beat, then launches.
function M.update(m, dt, autoplay)
  if m.phase == "build" and autoplay and not m.bot_placed then
    m.bot_timer = m.bot_timer + dt
    if m.bot_timer >= 0.25 then
      local b = M.bot(m.def)
      for i, p in ipairs(b.place) do m.place[i] = p end
      m.selected = 0
      m.bot_placed = true
      m.bot_timer = 0
      m.events[#m.events + 1] = "bot_place"
    end
  elseif m.phase == "build" and autoplay and m.bot_placed then
    m.bot_timer = m.bot_timer + dt
    if m.bot_timer >= 0.35 then
      M.launch(m)
    end
  elseif m.phase == "launching" then
    m.launch_clock = m.launch_clock + dt
    if m.launch_clock >= 2.2 then
      m.phase = "done"
      m.over = true
      m.won = m.result.win
      m.stars = m.won and M.stars_for(m, m.result.score) or 0
      m.events[#m.events + 1] = m.won and "win" or "lose"
    end
  end
end

return M
