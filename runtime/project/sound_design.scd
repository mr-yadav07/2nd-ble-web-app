// 36-second stereo ambience/SFX render for the 9-scene short.
(
s.waitForBoot({
    var outPath = thisProcess.nowExecutingPath.dirname +/+ "audio/supercollider_sfx.wav";
    var duration = 36;
    SynthDef(\softWind, { |out=0, amp=0.045|
        var n = PinkNoise.ar(0.25) + BrownNoise.ar(0.2);
        var sig = LPF.ar(n, LFNoise1.kr(0.12).range(250, 850));
        sig = sig * SinOsc.kr(0.08).range(0.35, 0.8) * amp;
        Out.ar(out, (sig ! 2));
    }).add;
    SynthDef(\birds, { |out=0, amp=0.025, freq=2200|
        var env = EnvGen.kr(Env.perc(0.01, 0.28), doneAction: 2);
        var f = XLine.kr(freq, freq * 1.35, 0.16);
        Out.ar(out, ((SinOsc.ar(f) + SinOsc.ar(f*1.51)*0.25) * env * amp) ! 2);
    }).add;
    SynthDef(\rainBed, { |out=0, amp=0.075|
        var n = WhiteNoise.ar;
        var rain = HPF.ar(n, 1800) * LFNoise1.kr(7).range(0.15, 0.8);
        Out.ar(out, (rain * amp) ! 2);
    }).add;
    SynthDef(\footstep, { |out=0, amp=0.075|
        var env = EnvGen.kr(Env.perc(0.001, 0.12), doneAction: 2);
        var thump = LPF.ar(WhiteNoise.ar, 180) + SinOsc.ar(85);
        Out.ar(out, (thump * env * amp) ! 2);
    }).add;
    SynthDef(\magicChime, { |out=0, amp=0.035, freq=880|
        var env = EnvGen.kr(Env.perc(0.01, 1.1), doneAction: 2);
        var sig = SinOsc.ar([freq, freq*1.25, freq*1.5]).sum * 0.22;
        Out.ar(out, (FreeVerb.ar(sig, 0.65, 0.85, 0.35) * env * amp) ! 2);
    }).add;
    s.sync;
    s.record(outPath, numChannels: 2);
    Routine({
        var wind = Synth(\softWind);
        [1.0,2.8,5.2,7.1,18.0,20.5,29.0,34.0].do { |t|
            SystemClock.sched(t, { Synth(\birds, [\freq, rrand(1800,2800)]); nil; });
        };
        SystemClock.sched(4.0, { Synth(\rainBed); nil; });
        [10.8,11.5,12.2,12.9,13.6,14.3].do { |t|
            SystemClock.sched(t, { Synth(\footstep); nil; });
        };
        [21.0,27.0,34.5].do { |t|
            SystemClock.sched(t, { Synth(\magicChime); nil; });
        };
        SystemClock.sched(duration, {
            wind.free;
            s.stopRecording;
            1.0.wait;
            0.exit;
            nil;
        });
    }).play;
});
)
