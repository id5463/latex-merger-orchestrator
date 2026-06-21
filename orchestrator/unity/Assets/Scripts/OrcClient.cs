using System;
using System.Text;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Networking;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

public static class Orc
{
    public const string DefaultHost = "http://127.0.0.1:8080";

    public static string Host = DefaultHost;

    public static async Task<JObject> Run(string prompt, string provider, string apiKey,
        string baseUrl, string model, string session)
    {
        var body = new JObject
        {
            ["prompt"] = prompt,
            ["provider"] = provider,
            ["api_key"] = apiKey,
            ["base_url"] = baseUrl,
            ["model"] = model,
            ["session"] = session,
        };
        return await Post("/api/run", body);
    }

    public static async Task<JArray> GetSessions()
    {
        var req = UnityWebRequest.Get(Host + "/api/sessions");
        req.SetRequestHeader("Accept", "application/json");
        await req.SendWebRequest();
        return JArray.Parse(req.downloadHandler.text);
    }

    public static async Task<JArray> GetHistory(string session)
    {
        var req = UnityWebRequest.Get(Host + "/api/history/" + session);
        req.SetRequestHeader("Accept", "application/json");
        await req.SendWebRequest();
        return JArray.Parse(req.downloadHandler.text);
    }

    public static async Task<bool> DeleteSession(string session)
    {
        var req = UnityWebRequest.Delete(Host + "/api/sessions/" + session);
        await req.SendWebRequest();
        var r = JObject.Parse(req.downloadHandler.text);
        return r["deleted"]?.Value<bool>() ?? false;
    }

    static async Task<JObject> Post(string path, JObject body)
    {
        var json = body.ToString(Formatting.None);
        using var req = new UnityWebRequest(Host + path, "POST");
        req.uploadHandler = new UploadHandlerRaw(Encoding.UTF8.GetBytes(json));
        req.downloadHandler = new DownloadHandlerBuffer();
        req.SetRequestHeader("Content-Type", "application/json");
        await req.SendWebRequest();
        if (req.result != UnityWebRequest.Result.Success)
            return new JObject { ["error"] = req.error, ["success"] = false };
        return JObject.Parse(req.downloadHandler.text);
    }
}

public static class UnityWebRequestExtensions
{
    public static Task SendWebRequest(this UnityWebRequest req)
    {
        var tcs = new TaskCompletionSource<bool>();
        var op = req.SendWebRequest();
        op.completed += _ => tcs.SetResult(req.result == UnityWebRequest.Result.Success);
        return tcs.Task;
    }
}
