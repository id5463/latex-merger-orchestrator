using System.Collections.Generic;
using Newtonsoft.Json.Linq;
using UnityEngine;
using UnityEngine.UIElements;

public class MainPanel : MonoBehaviour
{
    // -- references set from UXML --
    TextField m_provider, m_apiKey, m_baseUrl, m_model, m_session, m_prompt;
    ScrollView m_messages, m_sessionsList;
    VisualElement m_inputArea;
    Button m_sendBtn;

    List<string> m_hist = new();

    void OnEnable()
    {
        var root = GetComponent<UIDocument>().rootVisualElement;
        m_provider = root.Q<TextField>("provider");
        m_apiKey   = root.Q<TextField>("api_key");
        m_baseUrl  = root.Q<TextField>("base_url");
        m_model    = root.Q<TextField>("model");
        m_session  = root.Q<TextField>("session");
        m_prompt   = root.Q<TextField>("prompt");
        m_messages = root.Q<ScrollView>("messages");
        m_sessionsList = root.Q<ScrollView>("sessions-list");
        m_sendBtn  = root.Q<Button>("send-btn");

        m_prompt.RegisterCallback<KeyDownEvent>(evt =>
        {
            if (evt.keyCode == KeyCode.Return && !evt.shiftKey)
            {
                evt.StopPropagation();
                Send();
            }
        });
        m_sendBtn.clicked += Send;
        InvokeRepeating(nameof(RefreshSessions), 1f, 3f);
        RefreshSessions();
    }

    async void Send()
    {
        var p = m_prompt.value.Trim();
        if (string.IsNullOrEmpty(p)) return;
        AddMsg("user", p);
        m_prompt.value = "";
        m_sendBtn.SetEnabled(false);

        try
        {
            var r = await Orc.Run(p,
                m_provider.value, m_apiKey.value,
                m_baseUrl.value, m_model.value,
                m_session.value);
            if (r["error"] != null)
                AddMsg("error", r["error"].Value<string>());
            else if (r["outputs"] is JArray arr)
            {
                var text = "";
                foreach (var o in arr)
                    text += (o is JValue ? o.Value<string>() : o.ToString(Newtonsoft.Json.Formatting.Indented)) + "\n\n";
                AddMsg("assistant", text.Trim());
            }
        }
        catch (System.Exception e)
        {
            AddMsg("error", e.Message);
        }
        m_sendBtn.SetEnabled(true);
        RefreshSessions();
    }

    void AddMsg(string role, string content)
    {
        var label = new Label(content) { enableRichText = false };
        label.AddToClassList("msg-" + role);
        m_messages.Add(label);
        m_messages.schedule.Execute(() => m_messages.verticalScroller.value = 1f);
    }

    async void RefreshSessions()
    {
        try
        {
            var list = await Orc.GetSessions();
            m_sessionsList.Clear();
            foreach (var s in list)
            {
                var name = s["name"]?.Value<string>() ?? "";
                var turns = s["turns"]?.Value<int>() ?? 0;
                var row = new VisualElement();
                row.AddToClassList("session-row");
                var lbl = new Label($"{name} ({turns})");
                lbl.AddToClassList("session-name");
                lbl.RegisterCallback<ClickEvent>(_ => { m_session.value = name; LoadHistory(); });
                var del = new Label("✕");
                del.AddToClassList("session-del");
                del.RegisterCallback<ClickEvent>(async _ => { await Orc.DeleteSession(name); RefreshSessions(); });
                row.Add(lbl); row.Add(del);
                m_sessionsList.Add(row);
            }
        }
        catch { }
    }

    async void LoadHistory()
    {
        var n = m_session.value;
        if (string.IsNullOrEmpty(n)) return;
        m_messages.Clear();
        try
        {
            var h = await Orc.GetHistory(n);
            foreach (var m in h)
                AddMsg(m["role"]?.Value<string>() ?? "user", m["content"]?.Value<string>() ?? "");
        }
        catch { }
    }
}
