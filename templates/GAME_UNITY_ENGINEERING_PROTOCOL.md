# Game and Unity Engineering Protocol

Reference protocol for Unity (2022.3 LTS, 2023 LTS, Unity 6+) gameplay architecture, rendering, UI, physics, memory management, and editor automation.

## 1. Core Operational Invariants

1. **Zero GC allocations in hot paths**: never allocate managed memory (`new`, LINQ, string concatenation, boxing, per-frame coroutine enumerators) inside `Update`, `FixedUpdate`, `LateUpdate`, or render callbacks. Use cached buffers, `ref readonly`, structs, and `UnityEngine.Pool.ObjectPool<T>`.
2. **Lifecycle boundary discipline**:
   - `Awake()`: cache self/child references and initialize internal component state.
   - `OnEnable()`: subscribe listeners and reset transient pooled state.
   - `Start()`: resolve cross-object dependencies.
   - `FixedUpdate()`: physics simulation and `Rigidbody`/`Rigidbody2D` velocity/force calls only.
   - `Update()`: input sampling, timers, and visual transforms scaled by `Time.deltaTime` (`Time.unscaledDeltaTime` for pause-immune UI).
   - `LateUpdate()`: camera tracking and post-movement alignment.
   - `OnDisable()` / `OnDestroy()`: unsubscribe all events, stop coroutines/tweens, and release `NativeContainer`/unmanaged handles.
3. **Encapsulation & serialization**: use `[SerializeField] private` fields with read-only properties instead of mutable `public` fields.
4. **Lookup caching**: never call `GetComponent<T>()`, `Find*()`, or `Camera.main` inside per-frame loops.
5. **Transactional editor safety**: record scene/prefab edits with `Undo.RecordObject` / `Undo.RegisterCreatedObjectUndo`, edit serialized fields via `SerializedObject`/`SerializedProperty` + `ApplyModifiedProperties()`, and call `EditorUtility.SetDirty` + `AssetDatabase.SaveAssets()` for disk assets. Keep editor APIs in Editor `.asmdef` assemblies or `#if UNITY_EDITOR`.
6. **Assembly modularity**: isolate Runtime, Editor, and Test code using `.asmdef` definitions to prevent circular dependencies and reduce compilation times.

## 2. Subsystem Guidelines

- **Architecture**: prefer decoupled C# events, `ScriptableObject` event channels, and allocation-free state machines over tightly coupled singletons.
- **URP & Shaders**: use Unity 6 `ScriptableRendererFeature` with `RecordRenderGraph` (`RenderGraph`) for custom render passes; preserve SRP Batcher compatibility (`CBUFFER_START(UnityPerMaterial)`).
- **UI**: prefer UI Toolkit (UXML/USS) for editor tools and data-bound UI; for uGUI, separate static and dynamic `Canvas` roots, disable unnecessary `Raycast Target` flags, and use TextMeshPro SDF fonts.
- **Physics**: prefer `Physics.*NonAlloc` / `Physics2D.*NonAlloc`, explicit `LayerMask` bitmasks, and `Rigidbody` interpolation.
- **Assets & Addressables**: pair every `Addressables.LoadAssetAsync` / `InstantiateAsync` with explicit release paths; pack sprites in Sprite Atlases and validate platform compression presets.
- **DOTS / ECS**: reserve `ISystem`, `IJobEntity`, `[BurstCompile]`, and `Unity.Mathematics` SIMD math for high-entity-count simulation loops.

## 3. Verification Checklist

- Zero compiler warnings in Runtime and Editor assemblies.
- Profiler check confirms zero per-frame GC allocations in active gameplay loops.
- EditMode and PlayMode tests pass in batchmode (`-runTests`).
