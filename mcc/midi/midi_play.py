import mido
import time
import rtmidi
import threading

class MidiPlayer:
    def __init__(self):
        self.active_notes = set()  # 現在鳴っているノートを管理するセット
        self.midiout = None
        self.current_octave = 0
        self.playing = False
        self.play_thread = None
        self.stop_event = threading.Event()
    
    def find_ms_gs_port(self):
        """
        利用可能なMIDI出力ポートから、"Microsoft GS Wavetable Synth" を含むポートのインデックスを返す。
        見つからなければ None を返す。
        """
        ports = self.midiout.get_ports()
        for i, port in enumerate(ports):
            if "Microsoft GS Wavetable Synth" in port:
                return i
        return None
    
    def initialize(self):
        # python-rtmidi の MIDI 出力インスタンスを生成
        self.midiout = rtmidi.MidiOut()
        port_index = self.find_ms_gs_port()
        if port_index is not None:
            print("Microsoft GS Wavetable Synth ポートを使用します。")
            self.midiout.open_port(port_index)
        else:
            print("Microsoft GS Wavetable Synth ポートが見つかりませんでした。")
            ports = self.midiout.get_ports()
            if ports:
                print("代替として、最初のポートを使用します。")
                self.midiout.open_port(0)
            else:
                print("利用可能なポートが見つからないため、仮想ポートを作成します。")
                self.midiout.open_virtual_port("Virtual MIDI Output")
    
    def note_on(self, note, velocity=64, channel=0):
        """ノートオンメッセージを送信し、アクティブノートリストに追加"""
        # オクターブ調整を適用
        adjusted_note = note + (self.current_octave * 12)
        
        # MIDI範囲内（0-127）に収める
        if 0 <= adjusted_note <= 127:
            msg = mido.Message('note_on', note=adjusted_note, velocity=velocity, channel=channel)
            self.midiout.send_message(msg.bytes())
            self.active_notes.add((adjusted_note, channel))
        else:
            print(f"警告: ノート{adjusted_note}はMIDI範囲外です")
    
    def note_off(self, note, channel=0):
        """ノートオフメッセージを送信し、アクティブノートリストから削除"""
        # オクターブ調整を適用
        adjusted_note = note + (self.current_octave * 12)
        
        # MIDI範囲内（0-127）に収める
        if 0 <= adjusted_note <= 127:
            msg = mido.Message('note_off', note=adjusted_note, velocity=0, channel=channel)
            self.midiout.send_message(msg.bytes())
            self.active_notes.discard((adjusted_note, channel))
        else:
            # すでに鳴っている音の場合は、そのノート番号でオフにする
            active_notes_copy = list(self.active_notes)
            for note_num, ch in active_notes_copy:
                if ch == channel:
                    msg = mido.Message('note_off', note=note_num, velocity=0, channel=channel)
                    self.midiout.send_message(msg.bytes())
                    self.active_notes.discard((note_num, channel))
    
    def stop_all_notes(self):
        """現在アクティブなすべてのノートを停止する"""
        # アクティブノートのコピーを取得（イテレート中に変更するため）
        active_notes_copy = list(self.active_notes)
        for note, channel in active_notes_copy:
            # 直接ノートオフ（調整済みの値）
            msg = mido.Message('note_off', note=note, velocity=0, channel=channel)
            self.midiout.send_message(msg.bytes())
        self.active_notes.clear()
    
    def change_octave(self, octave_value):
        """
        オクターブ値を設定し、必要に応じて現在の音を停止する
        octave_value: 設定する絶対的なオクターブ値（相対値ではない）
        """
        # 文字列が渡された場合を考慮
        try:
            octave_value = int(octave_value)
        except (ValueError, TypeError):
            return
            
        # 現在の音を停止
        self.stop_all_notes()
        
        # オクターブを設定（相対値ではなく絶対値に設定）
        self.current_octave = octave_value
        print(f"オクターブを {self.current_octave} に設定しました")
    
    def play_midi_file(self, midi_file_path):
        """MIDIファイルの再生を別スレッドで開始"""
        if self.playing:
            self.stop_playback()
        
        self.stop_event.clear()
        self.playing = True
        self.play_thread = threading.Thread(target=self._play_midi_file_thread, args=(midi_file_path,))
        self.play_thread.daemon = True  # メインスレッド終了時に自動終了
        self.play_thread.start()
    
    def _play_midi_file_thread(self, midi_file_path):
        """スレッドでMIDIファイルを再生する実装"""
        try:
            midi_file = mido.MidiFile(midi_file_path)
            
            print("MIDIファイルの再生を開始します...")
            # MIDIメッセージを処理しながら、アクティブノートを追跡
            for msg in midi_file.play():
                if self.stop_event.is_set():
                    break
                
                if msg.type == 'note_on' and msg.velocity > 0:
                    # オクターブ調整を適用したノートオン
                    adjusted_note = msg.note + (self.current_octave * 12)
                    if 0 <= adjusted_note <= 127:
                        adjusted_msg = mido.Message('note_on', note=adjusted_note, 
                                                  velocity=msg.velocity, channel=msg.channel)
                        self.midiout.send_message(adjusted_msg.bytes())
                        self.active_notes.add((adjusted_note, msg.channel))
                
                elif msg.type == 'note_on' and msg.velocity == 0 or msg.type == 'note_off':
                    # オクターブ調整を適用したノートオフ
                    adjusted_note = msg.note + (self.current_octave * 12)
                    if 0 <= adjusted_note <= 127:
                        adjusted_msg = mido.Message('note_off', note=adjusted_note, 
                                                  velocity=0, channel=msg.channel)
                        self.midiout.send_message(adjusted_msg.bytes())
                        self.active_notes.discard((adjusted_note, msg.channel))
                
                elif not msg.is_meta:
                    # その他のMIDIメッセージは単にそのまま送信
                    self.midiout.send_message(msg.bytes())
            
            print("再生が終了しました。")
        except Exception as e:
            print(f"再生エラー: {e}")
        finally:
            # 念のため、再生後に全ての音を停止
            self.stop_all_notes()
            self.playing = False
    
    def stop_playback(self):
        """再生を停止"""
        if self.playing:
            self.stop_event.set()
            if self.play_thread and self.play_thread.is_alive():
                self.play_thread.join(1.0)  # 最大1秒待機
            self.stop_all_notes()
            self.playing = False
    
    def close(self):
        """MIDIポートを閉じる前に全ての音を停止する"""
        self.stop_playback()
        if self.midiout:
            self.midiout.close_port()