/**
 * Web Audio API Sound Synthesizer for Warehouse Audio Feedback
 */

class SoundEngine {
  constructor() {
    this.ctx = null;
    this.muted = false;
  }

  init() {
    if (!this.ctx && (window.AudioContext || window.webkitAudioContext)) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioCtx();
    }
  }

  playBeep(freq = 1800, type = 'sine', duration = 0.08) {
    if (this.muted) return;
    try {
      this.init();
      if (!this.ctx) return;
      if (this.ctx.state === 'suspended') {
        this.ctx.resume();
      }
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      
      osc.type = type;
      osc.frequency.setValueAtTime(freq, this.ctx.currentTime);
      gain.gain.setValueAtTime(0.12, this.ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, this.ctx.currentTime + duration);

      osc.connect(gain);
      gain.connect(this.ctx.destination);

      osc.start();
      osc.stop(this.ctx.currentTime + duration);
    } catch (e) {
      console.warn("Audio playback failed:", e);
    }
  }

  playScanSuccess() {
    // Crisp double-tone barcode scanner bleep
    this.playBeep(2400, 'sine', 0.06);
    setTimeout(() => this.playBeep(3200, 'sine', 0.08), 70);
  }

  playDecisionApproved() {
    // Harmonic triple-chord chime
    this.playBeep(523.25, 'triangle', 0.15); // C5
    setTimeout(() => this.playBeep(659.25, 'triangle', 0.15), 100); // E5
    setTimeout(() => this.playBeep(783.99, 'triangle', 0.25), 200); // G5
  }

  playAlertWarning() {
    // Low double alert tone
    this.playBeep(440, 'sawtooth', 0.12);
    setTimeout(() => this.playBeep(330, 'sawtooth', 0.18), 120);
  }
}

export const sound = new SoundEngine();
