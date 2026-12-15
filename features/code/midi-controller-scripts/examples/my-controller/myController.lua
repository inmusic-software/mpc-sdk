-----------------------------------------------------------------------------------------------
-- myController.lua
--
-- Minimal example MPC controller script for an imaginary device with:
--   * 3 transport buttons (play, stop, record) that send notes and have an LED each
--   * 1 tap tempo button
--   * 8 faders that send CCs
--   * 4 endless encoders that send relative CCs
--   * 16 drum pads that send notes on MIDI channel 10
--
-- Change the note/CC numbers below to match your device's MIDI implementation.
-----------------------------------------------------------------------------------------------

----------------------------------------- CONSTANTS -------------------------------------------

local deviceName = "myController";     -- must match the file name; also used as the listener id
local midiPortIndex = 0;               -- Port ordering must match ordering in .ini file

local controlChannel = 0;              -- channels are zero-based: 0 is MIDI channel 1
local padChannel = 9;                  -- MIDI channel 10

local playButtonNote = 91;
local stopButtonNote = 92;
local recordButtonNote = 93;
local tapTempoButtonNote = 94;

local faderCCs = { 48, 49, 50, 51, 52, 53, 54, 55 };
local encoderCCs = { 16, 17, 18, 19 };

local firstPadNote = 36;
local numPads = 16;

local ledOff = 0;
local ledOn = 127;

------------------------------------- SHARED VARIABLES ----------------------------------------

local faderForCC = {};                 -- cc -> zero-based fader index, built in resetState()

----------------------------------------- FUNCTIONS -------------------------------------------

local function resetState()
    faderForCC = {};
    for i, cc in ipairs(faderCCs) do
        faderForCC[cc] = i - 1;        -- Lua tables are one-based, the interface is zero-based
    end
end

local function setLight(note, on)
    myController.midiOut.SendMIDINoteOn(controlChannel, note, on and ledOn or ledOff, midiPortIndex);
end

local function updatePlayLight(playing)
    setLight(playButtonNote, playing);
end

local function updateRecordLight(recordState)
    -- RecordState: 0 = off, 1 = record primed/pending, 2 = recording
    setLight(recordButtonNote, recordState ~= 0);
end

local function handleFader(faderIndex, value)
    -- Always bounds-check: the user can add and delete tracks at any time.
    if faderIndex < mpc.tracks.normalTracks.Count.value then
        mpc.tracks.normalTracks[faderIndex].Volume.value = value / 127;
    end
end

--------------------------- REQUIRED FUNCTIONS -------------------------
---------------------------- Called from MPC ---------------------------

function myController.HandleMIDINoteOn(channel, note, velocity)
    if note == playButtonNote then
        mpc.sequencer.TogglePlay();
    elseif note == stopButtonNote then
        mpc.sequencer.Stop();
    elseif note == recordButtonNote then
        mpc.sequencer.Record();
    end
end

function myController.HandleMIDINoteOff(channel, note, velocity)
end

function myController.HandleMIDICC(channel, cc, value)
    local faderIndex = faderForCC[cc];
    if faderIndex ~= nil then
        handleFader(faderIndex, value);
    end
end

function myController.HandleMIDISysex(sysexChars)
end

function myController.HandleTimer()
end

function myController.OnLoad()
    -- Script state survives disconnection and reconnection, so always start clean.
    resetState();

    -- Buttons and faders are handled by this script.
    myController.mappings.script.AddNoteToScript(controlChannel, playButtonNote);
    myController.mappings.script.AddNoteToScript(controlChannel, stopButtonNote);
    myController.mappings.script.AddNoteToScript(controlChannel, recordButtonNote);

    for _, cc in ipairs(faderCCs) do
        myController.mappings.script.AddCCToScript(controlChannel, cc);
    end

    -- Tap tempo, encoders and pads are routed straight to MPC controls.
    myController.mappings.controlSurface.AddNoteToControl(controlChannel, tapTempoButtonNote, "Tap Tempo");

    for i, cc in ipairs(encoderCCs) do
        myController.mappings.controlSurface.qlinks.AddInfiniteCCToQLink(controlChannel, cc, i - 1);
    end

    for pad = 0, numPads - 1 do
        myController.mappings.pads.AddNoteToMpcPad(padChannel, firstPadNote + pad, pad);
    end

    -- Follow MPC state. Listeners are not called on registration, so sync the lights by hand.
    mpc.sequencer.Playing:listen(updatePlayLight, deviceName);
    mpc.sequencer.RecordState:listen(updateRecordLight, deviceName);

    updatePlayLight(mpc.sequencer.Playing.value);
    updateRecordLight(mpc.sequencer.RecordState.value);
    setLight(stopButtonNote, false);
end

function myController.OnUnload()
    -- Undo everything OnLoad did.
    mpc.sequencer.Playing:stopListening(deviceName);
    mpc.sequencer.RecordState:stopListening(deviceName);

    setLight(playButtonNote, false);
    setLight(stopButtonNote, false);
    setLight(recordButtonNote, false);

    myController.mappings.script.RemoveNoteToScript(controlChannel, playButtonNote);
    myController.mappings.script.RemoveNoteToScript(controlChannel, stopButtonNote);
    myController.mappings.script.RemoveNoteToScript(controlChannel, recordButtonNote);

    for _, cc in ipairs(faderCCs) do
        myController.mappings.script.RemoveCCToScript(controlChannel, cc);
    end

    myController.mappings.controlSurface.RemoveNoteToControl(controlChannel, tapTempoButtonNote);

    for _, cc in ipairs(encoderCCs) do
        myController.mappings.controlSurface.qlinks.RemoveInfiniteCCToQLink(controlChannel, cc);
    end

    for pad = 0, numPads - 1 do
        myController.mappings.pads.RemoveNoteToMpcPad(padChannel, firstPadNote + pad);
    end
end
