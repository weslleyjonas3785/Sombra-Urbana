// SOMBRA URBANA - programa que abre o jogo. Antes de abrir, compara os arquivos com a ultima versao publicada no GitHub
// (manifesto.json da release mais nova) e baixa so o que mudou, mostrando a barra "Atualizacao em andamento".
// Compilado por publicar.ps1 com o compilador C# que ja vem no Windows. Sem internet, abre o jogo do jeito que esta.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Reflection;
using System.Security.Cryptography;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

class Lancador : Form
{
    const string REPO = "weslleyjonas3785/Sombra-Urbana";
    static readonly string BASE = AppDomain.CurrentDomain.BaseDirectory, JOGO = Path.Combine(BASE, "Jogo"), CARIMBO = Path.Combine(BASE, "instalado.json");
    string titulo = "Procurando atualizações...", detalhe = ""; double parte = 0; Image fundo; bool fechou;

    Lancador()
    {
        Text = "Sombra Urbana"; FormBorderStyle = FormBorderStyle.None; StartPosition = FormStartPosition.CenterScreen; ClientSize = new Size(800, 450); DoubleBuffered = true; BackColor = Color.Black;
        try { fundo = Image.FromStream(typeof(Lancador).Assembly.GetManifestResourceStream("fundo.jpg")); Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath); } catch { }
        KeyPreview = true; KeyDown += delegate(object s, KeyEventArgs e) { if (e.KeyCode == Keys.Escape) Close(); };
        FormClosed += delegate { fechou = true; };
        Shown += delegate { var t = new Thread(Trabalha); t.IsBackground = true; t.Start(); };
    }

    protected override void OnPaint(PaintEventArgs e)
    {
        Graphics g = e.Graphics; g.SmoothingMode = SmoothingMode.AntiAlias; g.TextRenderingHint = System.Drawing.Text.TextRenderingHint.ClearTypeGridFit;
        if (fundo != null) g.DrawImage(fundo, 0, 0, 800, 450);
        using (var b = new SolidBrush(Color.FromArgb(205, 6, 9, 14))) g.FillRectangle(b, 0, 335, 800, 115);
        using (var f = new Font("Segoe UI Semibold", 15)) using (var b = new SolidBrush(Color.FromArgb(255, 205, 130))) g.DrawString(titulo, f, b, 28, 347);
        using (var f = new Font("Segoe UI", 9.5f)) { g.DrawString(detalhe, f, Brushes.Gainsboro, 30, 412); string p = (int)(parte * 100) + "%"; g.DrawString(p, f, Brushes.Gainsboro, 772 - g.MeasureString(p, f).Width, 412); }
        using (var b = new SolidBrush(Color.FromArgb(40, 46, 56))) g.FillRectangle(b, 30, 388, 740, 14);
        int w = (int)(740 * Math.Max(0, Math.Min(1, parte)));
        if (w > 1) using (var b = new LinearGradientBrush(new Rectangle(30, 388, 740, 14), Color.FromArgb(214, 96, 12), Color.FromArgb(255, 196, 92), 0f)) g.FillRectangle(b, 30, 388, w, 14);
    }

    void Mostra(string t, string d, double p) { titulo = t; detalhe = d; parte = p; if (!fechou) try { BeginInvoke((Action)Invalidate); } catch { } }

    static string Resumo(string arq) { using (var h = SHA256.Create()) using (var s = File.OpenRead(arq)) return BitConverter.ToString(h.ComputeHash(s)).Replace("-", "").ToLower(); }
    static HttpWebRequest Pede(string url) { var r = (HttpWebRequest)WebRequest.Create(url); r.UserAgent = "SombraUrbana"; r.Timeout = 12000; r.ReadWriteTimeout = 60000; return r; }
    static string MB(long n) { return (n / 1048576.0).ToString("0") + " MB"; }

    // caminho seguro: nunca sai da pasta do jogo
    static string Dentro(string nome)
    {
        string c = Path.GetFullPath(Path.Combine(JOGO, nome.Replace('/', '\\')));
        if (!c.StartsWith(Path.GetFullPath(JOGO) + "\\", StringComparison.OrdinalIgnoreCase)) throw new Exception("caminho estranho no manifesto");
        return c;
    }

    void Trabalha()
    {
        var js = new JavaScriptSerializer(); js.MaxJsonLength = int.MaxValue; string erro = null;
        try { if (File.Exists(Application.ExecutablePath + ".velho")) File.Delete(Application.ExecutablePath + ".velho"); } catch { }
        try
        {
            ServicePointManager.SecurityProtocol = SecurityProtocolType.Tls12; string txt;
            using (var r = Pede("https://github.com/" + REPO + "/releases/latest/download/manifesto.json").GetResponse()) using (var l = new StreamReader(r.GetResponseStream())) txt = l.ReadToEnd();
            var m = js.Deserialize<Dictionary<string, object>>(txt); var arquivos = (System.Collections.ArrayList)m["arquivos"];
            // o que ja esta instalado (o carimbo evita ler arquivos de varios GB a cada abertura)
            var tem = new Dictionary<string, string>(); try { foreach (var k in js.Deserialize<Dictionary<string, string>>(File.ReadAllText(CARIMBO))) tem[k.Key] = k.Value; } catch { }
            var falta = new List<Dictionary<string, object>>(); long total = 0, feito = 0; var nomes = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (Dictionary<string, object> a in arquivos)
            {
                string n = (string)a["nome"], h = (string)a["sha256"], c = Dentro(n); long tam = Convert.ToInt64(a["tamanho"]); nomes.Add(c); string x;
                bool ok = File.Exists(c) && new FileInfo(c).Length == tam && ((tem.TryGetValue(n, out x) && x == h) || Resumo(c) == h);
                if (ok) tem[n] = h; else { falta.Add(a); foreach (Dictionary<string, object> p in (System.Collections.ArrayList)a["partes"]) total += Convert.ToInt64(p["tamanho"]); }
            }
            foreach (var a in falta)
            {
                string n = (string)a["nome"], c = Dentro(n), novo = c + ".novo"; Directory.CreateDirectory(Path.GetDirectoryName(c));
                using (var sai = File.Create(novo))
                    foreach (Dictionary<string, object> p in (System.Collections.ArrayList)a["partes"])
                    {
                        string url = (string)p["url"]; if (!url.StartsWith("https://github.com/" + REPO + "/releases/download/")) throw new Exception("endereco estranho no manifesto");
                        long antes = feito, ini = sai.Position; int bruto = Convert.ToInt32(p["bruto"]);
                        // pedaco igual ao que ja esta no disco: copia em vez de baixar
                        if (File.Exists(c) && new FileInfo(c).Length >= ini + bruto)
                        {
                            var q0 = new byte[bruto]; using (var v = File.OpenRead(c)) { v.Position = ini; int lido = 0, k; while (lido < bruto && (k = v.Read(q0, lido, bruto - lido)) > 0) lido += k; }
                            string r0; using (var h = SHA256.Create()) r0 = BitConverter.ToString(h.ComputeHash(q0)).Replace("-", "").ToLower();
                            if (r0 == (string)p["sha256"]) { sai.Write(q0, 0, bruto); feito += Convert.ToInt64(p["tamanho"]); Mostra("Atualização em andamento", MB(feito) + " de " + MB(total), total > 0 ? (double)feito / total : 1); continue; }
                        }
                        for (int vez = 1; ; vez++)
                            try
                            {
                                feito = antes; sai.SetLength(ini); sai.Position = ini;
                                using (var r = Pede(url).GetResponse()) using (var s = new Conta(r.GetResponseStream(), delegate(int q) { feito += q; Mostra("Atualização em andamento", MB(feito) + " de " + MB(total), total > 0 ? (double)feito / total : 1); })) using (var z = new GZipStream(s, CompressionMode.Decompress)) z.CopyTo(sai, 1 << 20);
                                break;
                            }
                            catch (Exception) { if (vez == 4 || fechou) throw; Thread.Sleep(1500 * vez); }
                    }
                if (Resumo(novo) != (string)a["sha256"]) { File.Delete(novo); throw new Exception("arquivo baixado com defeito: " + n); }
                if (File.Exists(c)) File.Delete(c); File.Move(novo, c); tem[n] = (string)a["sha256"]; File.WriteAllText(CARIMBO, js.Serialize(tem));
            }
            // arquivos de versoes antigas do proprio jogo (so os que este programa instalou)
            foreach (var k in new List<string>(tem.Keys)) { string c = Dentro(k); if (!nomes.Contains(c)) { try { File.Delete(c); } catch { } tem.Remove(k); } }
            File.WriteAllText(CARIMBO, js.Serialize(tem));
            // o proprio programa mudou?
            object o; if (m.TryGetValue("lancador", out o))
            {
                var p = (Dictionary<string, object>)o; string eu = Application.ExecutablePath, url = (string)p["url"];
                if ((string)p["sha256"] != Resumo(eu) && url.StartsWith("https://github.com/" + REPO + "/releases/download/"))
                {
                    using (var r = Pede(url).GetResponse()) using (var s = r.GetResponseStream()) using (var f = File.Create(eu + ".novo")) s.CopyTo(f);
                    if (Resumo(eu + ".novo") == (string)p["sha256"]) { File.Move(eu, eu + ".velho"); File.Move(eu + ".novo", eu); } else File.Delete(eu + ".novo");
                }
            }
        }
        catch (Exception x) { erro = x.Message; }
        string exe = null; try { foreach (var f in Directory.GetFiles(JOGO, "*.exe")) { exe = f; break; } } catch { }
        if (fechou) return;
        if (exe == null) { Mostra("Não consegui baixar o jogo", "Confira a internet e abra de novo. " + erro, 0); return; }
        Mostra("Abrindo o jogo", erro == null ? "Tudo atualizado" : "Sem conexão com as atualizações", 1); Thread.Sleep(500);
        Process.Start(new ProcessStartInfo(exe) { WorkingDirectory = JOGO, UseShellExecute = false }); Thread.Sleep(1500); try { BeginInvoke((Action)Close); } catch { }
    }

    class Conta : Stream
    {
        Stream s; Action<int> f; public Conta(Stream a, Action<int> b) { s = a; f = b; }
        public override int Read(byte[] b, int o, int c) { int n = s.Read(b, o, c); f(n); return n; }
        public override bool CanRead { get { return true; } } public override bool CanSeek { get { return false; } } public override bool CanWrite { get { return false; } }
        public override long Length { get { throw new NotSupportedException(); } } public override long Position { get { throw new NotSupportedException(); } set { throw new NotSupportedException(); } }
        public override void Flush() { } public override long Seek(long a, SeekOrigin b) { throw new NotSupportedException(); } public override void SetLength(long a) { throw new NotSupportedException(); } public override void Write(byte[] a, int b, int c) { throw new NotSupportedException(); }
        protected override void Dispose(bool d) { if (d) s.Dispose(); base.Dispose(d); }
    }

    // 1a vez: copia este programa para a pasta do usuario e abre de la (com um portatil.txt ao lado, roda onde estiver)
    static bool Instala()
    {
        string eu = Application.ExecutablePath, teste = Environment.GetEnvironmentVariable("SOMBRA_TESTE");
        string pasta = teste != null ? Path.Combine(teste, "instalado") : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "Sombra Urbana"), la = Path.Combine(pasta, "SombraUrbana.exe");
        if (File.Exists(CARIMBO) || File.Exists(Path.Combine(BASE, "portatil.txt"))) return false;
        if (string.Equals(eu, la, StringComparison.OrdinalIgnoreCase)) return false;
        try { Directory.CreateDirectory(pasta); if (!File.Exists(la) || !File.Exists(Path.Combine(pasta, "instalado.json"))) File.Copy(eu, la, true); Process.Start(new ProcessStartInfo(la) { WorkingDirectory = pasta, UseShellExecute = false }); return true; }
        catch { return false; }
    }

    // atalho com a capa do jogo; so uma vez, para nao voltar se a pessoa apagar
    static void Atalho()
    {
        string marca = Path.Combine(BASE, "atalho.txt"), eu = Application.ExecutablePath; if (File.Exists(marca) || File.Exists(Path.Combine(BASE, "portatil.txt"))) return;
        try
        {
            string mesa = Environment.GetEnvironmentVariable("SOMBRA_TESTE") ?? Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            Type t = Type.GetTypeFromProgID("WScript.Shell"); object w = Activator.CreateInstance(t); object a = t.InvokeMember("CreateShortcut", BindingFlags.InvokeMethod, null, w, new object[] { Path.Combine(mesa, "Sombra Urbana.lnk") });
            foreach (var p in new[] { new[] { "TargetPath", eu }, new[] { "WorkingDirectory", BASE }, new[] { "IconLocation", eu + ",0" }, new[] { "Description", "Sombra Urbana" } }) a.GetType().InvokeMember(p[0], BindingFlags.SetProperty, null, a, new object[] { p[1] });
            a.GetType().InvokeMember("Save", BindingFlags.InvokeMethod, null, a, null); File.WriteAllText(marca, "ok");
        }
        catch { }
    }

    [STAThread]
    static void Main()
    {
        if (Instala()) return;
        bool primeiro; using (var u = new Mutex(true, "SombraUrbanaLancador", out primeiro)) { if (!primeiro) return; Atalho(); Application.EnableVisualStyles(); Application.Run(new Lancador()); }
    }
}