#if UNITY_EDITOR
using System.Collections.Generic; using System.IO; using UnityEngine;
namespace SKM
{
    /// Yalnızca editörde: oyunun gerçek ses çıkışını wav olarak kaydeder.
    public class SesKayit : MonoBehaviour
    {
        readonly List<float> v = new(); int k = 2, hz; volatile bool acik; public static SesKayit Bas() { var l = FindAnyObjectByType<AudioListener>(); var s = l.gameObject.AddComponent<SesKayit>(); s.hz = AudioSettings.outputSampleRate; s.acik = true; return s; }
        void OnAudioFilterRead(float[] d, int c) { if (!acik) return; k = c; lock (v) v.AddRange(d); }
        public int Bitir(string yol) { acik = false; float[] a; lock (v) a = v.ToArray(); using var w = new BinaryWriter(File.Create(yol)); int n = a.Length * 4; w.Write(new[] { 'R', 'I', 'F', 'F' }); w.Write(36 + n); w.Write(new[] { 'W', 'A', 'V', 'E', 'f', 'm', 't', ' ' }); w.Write(16); w.Write((short)3); w.Write((short)k); w.Write(hz); w.Write(hz * k * 4); w.Write((short)(k * 4)); w.Write((short)32); w.Write(new[] { 'd', 'a', 't', 'a' }); w.Write(n); foreach (var x in a) w.Write(x); Destroy(this); return a.Length / k; }
    }
}
#endif
