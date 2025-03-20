import mido
import time
import rtmidi

class MidiPlayer:
    def __init__(self):
        self.active_notes = set()  # 現在鳴っているノートを管理するセット
        self.midiout = None
        self.current_octave = 0

    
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
        msg = mido.Message('note_on', note=note, velocity=velocity, channel=channel)
        self.midiout.send_message(msg.bytes())
        self.active_notes.add((note, channel))
    
    def note_off(self, note, channel=0):
        """ノートオフメッセージを送信し、アクティブノートリストから削除"""
        msg = mido.Message('note_off', note=note, velocity=0, channel=channel)
        self.midiout.send_message(msg.bytes())
        self.active_notes.discard((note, channel))
    
    def stop_all_notes(self):
        """現在アクティブなすべてのノートを停止する"""
        for note, channel in list(self.active_notes):
            self.note_off(note, channel)
        self.active_notes.clear()
    
    def change_octave(self, octave_shift):
        """オクターブを変更する前に、すべてのアクティブなノートを停止"""
        self.stop_all_notes()
        self.current_octave += octave_shift
        print(f"オクターブを {self.current_octave:+d} に変更しました")
    
    def play_midi_file(self, midi_file_path):
        """MIDIファイルを再生する"""
        midi_file = mido.MidiFile(midi_file_path)
        
        print("MIDIファイルの再生を開始します...")
        # MIDIメッセージを処理しながら、アクティブノートを追跡
        for msg in midi_file.play():
            if msg.type == 'note_on' and msg.velocity > 0:
                # ノートオン：アクティブノートリストに追加
                self.midiout.send_message(msg.bytes())
                self.active_notes.add((msg.note, msg.channel))
            elif msg.type == 'note_on' and msg.velocity == 0 or msg.type == 'note_off':
                # ノートオフ：アクティブノートリストから削除
                self.midiout.send_message(msg.bytes())
                self.active_notes.discard((msg.note, msg.channel))
            elif not msg.is_meta:
                # その他のMIDIメッセージは単にそのまま送信
                self.midiout.send_message(msg.bytes())
        
        print("再生が終了しました。")
        # 念のため、再生後に全ての音を停止
        self.stop_all_notes()
    
    def close(self):
        """MIDIポートを閉じる前に全ての音を停止する"""
        self.stop_all_notes()
        if self.midiout:
            self.midiout.close_port()

# def main():
#     player = MidiPlayer()
#     player.initialize()
    
#     # 再生するMIDIファイルのパスを指定
#     midi_file_path = "./sample/midi_sample.mid"
#     player.play_midi_file(midi_file_path)
    
#     # テスト: オクターブを変更してみる
#     # player.change_octave(1)  # 1オクターブ上げる
    
#     player.close()

# if __name__ == "__main__":
#     main()