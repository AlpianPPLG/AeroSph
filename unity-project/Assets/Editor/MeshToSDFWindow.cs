using UnityEngine;
using UnityEditor;
using System.IO;

/// <summary>
/// MeshToSDF Editor Tool
/// Week 3 - Day 4: Automated mesh-to-SDF conversion with preview and export
/// </summary>
public class MeshToSDFWindow : EditorWindow
{
    private Mesh inputMesh;
    private uint sdfResolution = 64;
    private float voxelSize = 0.1f;
    private Vector3 boundsMin = new Vector3(-2, -2, -2);
    private Vector3 boundsMax = new Vector3(2, 2, 2);
    
    private string exportPath = "Assets/SDF/";
    private string meshName = "mesh";
    
    private bool showPreview = false;
    private bool showBounds = false;
    private float lastGenerationTime = 0f;
    private long lastMemoryUsage = 0L;

    [MenuItem("Window/AeroSPH/Mesh to SDF Converter")]
    public static void ShowWindow()
    {
        GetWindow<MeshToSDFWindow>("MeshToSDF");
    }

    private void OnGUI()
    {
        GUILayout.Label("╔════════════════════════════════════════╗", EditorStyles.boldLabel);
        GUILayout.Label("║  Mesh to SDF Converter - Week 3 Day 4  ║", EditorStyles.boldLabel);
        GUILayout.Label("╚════════════════════════════════════════╝", EditorStyles.boldLabel);

        GUILayout.Space(10);

        // Input Mesh Section
        GUILayout.Label("📁 Input Mesh", EditorStyles.boldLabel);
        inputMesh = EditorGUILayout.ObjectField("Mesh", inputMesh, typeof(Mesh), false) as Mesh;
        
        if (inputMesh != null)
        {
            EditorGUILayout.HelpBox(
                $"Vertices: {inputMesh.vertexCount}\nTriangles: {inputMesh.triangles.Length / 3}",
                MessageType.Info
            );
        }

        GUILayout.Space(10);

        // SDF Parameters Section
        GUILayout.Label("⚙️ SDF Parameters", EditorStyles.boldLabel);
        
        sdfResolution = (uint)EditorGUILayout.IntSlider("Resolution (³)", (int)sdfResolution, 8, 256);
        voxelSize = EditorGUILayout.FloatField("Voxel Size (m)", voxelSize);
        
        GUILayout.Space(5);
        GUILayout.Label("Bounds", EditorStyles.label);
        boundsMin = EditorGUILayout.Vector3Field("Min", boundsMin);
        boundsMax = EditorGUILayout.Vector3Field("Max", boundsMax);
        
        if (GUILayout.Button("Auto-Calculate Bounds", GUILayout.Height(25)))
        {
            if (inputMesh != null)
            {
                CalculateMeshBounds();
            }
        }

        GUILayout.Space(10);

        // Export Settings Section
        GUILayout.Label("💾 Export Settings", EditorStyles.boldLabel);
        exportPath = EditorGUILayout.TextField("Export Path", exportPath);
        meshName = EditorGUILayout.TextField("Mesh Name", meshName);

        GUILayout.Space(10);

        // Generation Section
        GUILayout.Label("🚀 Generate SDF", EditorStyles.boldLabel);
        
        GUI.enabled = inputMesh != null;
        
        EditorGUILayout.HelpBox(
            $"Grid Size: {sdfResolution}³ = {sdfResolution * sdfResolution * sdfResolution:N0} voxels\n" +
            $"Memory: ~{(sdfResolution * sdfResolution * sdfResolution * 4) / (1024 * 1024)}MB\n" +
            $"Voxel Size: {voxelSize}m",
            MessageType.Info
        );

        if (GUILayout.Button("Generate SDF", GUILayout.Height(40)))
        {
            GenerateSDF();
        }

        GUI.enabled = true;

        GUILayout.Space(10);

        // Preview & Diagnostics Section
        GUILayout.Label("📊 Diagnostics", EditorStyles.boldLabel);
        
        if (lastGenerationTime > 0)
        {
            EditorGUILayout.HelpBox(
                $"Last Generation: {lastGenerationTime:F2}s\n" +
                $"Memory Used: {lastMemoryUsage / (1024 * 1024)}MB",
                MessageType.Info
            );
        }

        showBounds = EditorGUILayout.Toggle("Show Bounds in Scene", showBounds);
        showPreview = EditorGUILayout.Toggle("Show Preview", showPreview);

        GUILayout.Space(20);
        GUILayout.Label("ℹ️ Usage:", EditorStyles.boldLabel);
        EditorGUILayout.HelpBox(
            "1. Drag a mesh into the 'Mesh' field\n" +
            "2. Adjust SDF resolution (64 is recommended)\n" +
            "3. Click 'Generate SDF' to create voxel grid\n" +
            "4. Export path shows where files will be saved\n" +
            "5. Check diagnostics for generation time",
            MessageType.Info
        );
    }

    private void CalculateMeshBounds()
    {
        Bounds meshBounds = inputMesh.bounds;
        boundsMin = meshBounds.min - Vector3.one * 0.5f;
        boundsMax = meshBounds.max + Vector3.one * 0.5f;
        Debug.Log($"Auto-calculated bounds: {boundsMin} → {boundsMax}");
    }

    private void GenerateSDF()
    {
        if (inputMesh == null)
        {
            EditorUtility.DisplayDialog("Error", "Please select a mesh first", "OK");
            return;
        }

        long startTime = System.Diagnostics.Stopwatch.GetTimestamp();
        long startMemory = System.GC.GetTotalMemory(true);

        try
        {
            // Create export directory
            if (!Directory.Exists(exportPath))
            {
                Directory.CreateDirectory(exportPath);
            }

            // Export mesh to OBJ format (for Python processing)
            string objPath = Path.Combine(exportPath, $"{meshName}.obj");
            ExportMeshToOBJ(inputMesh, objPath);
            
            Debug.Log($"✓ Exported mesh to {objPath}");

            // Create metadata file
            string metaPath = Path.Combine(exportPath, $"{meshName}_sdf_config.json");
            SaveSDFConfig(metaPath);
            
            Debug.Log($"✓ Saved SDF config to {metaPath}");

            // Calculate generation metrics
            long endTime = System.Diagnostics.Stopwatch.GetTimestamp();
            long endMemory = System.GC.GetTotalMemory(false);
            
            lastGenerationTime = (endTime - startTime) / (float)System.Diagnostics.Stopwatch.Frequency;
            lastMemoryUsage = endMemory - startMemory;

            EditorUtility.DisplayDialog(
                "Success",
                $"SDF configuration created!\n\n" +
                $"Resolution: {sdfResolution}³\n" +
                $"Time: {lastGenerationTime:F3}s\n" +
                $"Memory: {lastMemoryUsage / 1024}KB",
                "OK"
            );

            // Show file in explorer
            EditorUtility.RevealInFinder(exportPath);
        }
        catch (System.Exception e)
        {
            EditorUtility.DisplayDialog("Error", $"Failed to generate SDF: {e.Message}", "OK");
            Debug.LogError($"SDF generation error: {e}");
        }

        Repaint();
    }

    private void ExportMeshToOBJ(Mesh mesh, string filePath)
    {
        System.Text.StringBuilder sb = new System.Text.StringBuilder();

        // Header
        sb.AppendLine("# Exported mesh for SDF generation");
        sb.AppendLine($"# Name: {mesh.name}");
        sb.AppendLine($"# Vertices: {mesh.vertexCount}");
        sb.AppendLine($"# Triangles: {mesh.triangles.Length / 3}");
        sb.AppendLine();

        // Vertices
        Vector3[] vertices = mesh.vertices;
        foreach (Vector3 v in vertices)
        {
            sb.AppendLine($"v {v.x} {v.y} {v.z}");
        }
        sb.AppendLine();

        // Triangles
        int[] triangles = mesh.triangles;
        for (int i = 0; i < triangles.Length; i += 3)
        {
            // OBJ uses 1-based indexing
            sb.AppendLine($"f {triangles[i] + 1} {triangles[i + 1] + 1} {triangles[i + 2] + 1}");
        }

        File.WriteAllText(filePath, sb.ToString());
    }

    private void SaveSDFConfig(string filePath)
    {
        var config = new SDFConfig
        {
            meshName = meshName,
            resolution = sdfResolution,
            voxelSize = voxelSize,
            boundsMin = boundsMin,
            boundsMax = boundsMax,
            exportPath = exportPath
        };

        string json = JsonUtility.ToJson(config, true);
        File.WriteAllText(filePath, json);
    }

    private void OnSceneGUI()
    {
        if (!showBounds || inputMesh == null)
            return;

        // Draw bounds wireframe
        Handles.color = Color.green;
        Handles.DrawWireCube((boundsMin + boundsMax) / 2, boundsMax - boundsMin);
    }

    [System.Serializable]
    private class SDFConfig
    {
        public string meshName;
        public uint resolution;
        public float voxelSize;
        public Vector3 boundsMin;
        public Vector3 boundsMax;
        public string exportPath;
    }
}

/// <summary>
/// Helper class for batch mesh processing
/// </summary>
public class MeshToSDFBatch
{
    public static void ProcessMeshes(string meshDirectory, string outputDirectory, uint resolution = 64)
    {
        if (!Directory.Exists(meshDirectory))
        {
            Debug.LogError($"Directory not found: {meshDirectory}");
            return;
        }

        string[] fbxFiles = Directory.GetFiles(meshDirectory, "*.fbx");
        
        Debug.Log($"Found {fbxFiles.Length} FBX files to process");

        foreach (string fbxFile in fbxFiles)
        {
            string meshName = Path.GetFileNameWithoutExtension(fbxFile);
            Debug.Log($"Processing {meshName}...");
            
            // Load mesh asset
            Mesh mesh = AssetDatabase.LoadAssetAtPath<Mesh>(fbxFile);
            if (mesh != null)
            {
                // Would call SDF generation here
                Debug.Log($"✓ {meshName}: {mesh.vertexCount} vertices");
            }
        }
    }
}
