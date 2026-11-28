# Unity Game Engineering Protocol

Operational invariants and architectural guidelines for Unity (2022.3 LTS, 2023 LTS, Unity 6+).

## 1. Core Operational Invariants

1. **Zero GC allocations in hot paths**: never allocate managed memory (`new`, LINQ, string concatenation, boxing, per-frame coroutine enumerators) inside `Update`, `FixedUpdate`, `LateUpdate`, or render callbacks. Reuse cached collections, `ref readonly`, structs, and `UnityEngine.Pool.ObjectPool<T>`.
2. **Strict lifecycle boundaries**:
   - `Awake()`: cache self/child components and initialize internal state.
   - `OnEnable()`: subscribe to events and reset transient pooled state.
   - `Start()`: resolve cross-object references and start autonomous behavior.
   - `FixedUpdate()`: physics step logic and `Rigidbody`/`Rigidbody2D` forces/velocities only.
   - `Update()`: input sampling, timers, non-physics visual transforms (`* Time.deltaTime`).
   - `LateUpdate()`: camera tracking and post-movement adjustments.
   - `OnDisable()` / `OnDestroy()`: unsubscribe all listeners, stop coroutines/tweens, and dispose `NativeArray`/unmanaged handles.
3. **Serialization & encapsulation**: prefer `[SerializeField] private` fields with read-only properties (`public float Speed => speed;`) over mutable `public` fields.
4. **Cache lookups**: never call `GetComponent<T>()`, `Find*()`, or `Camera.main` in per-frame loops.
5. **Editor transactional safety**: record mutations with `Undo.RecordObject` / `Undo.RegisterCreatedObjectUndo`, mutate via `SerializedObject`/`SerializedProperty` + `ApplyModifiedProperties()`, and persist disk assets via `EditorUtility.SetDirty` + `AssetDatabase.SaveAssets()`. Isolate editor scripts in Editor `.asmdef` assemblies or `#if UNITY_EDITOR`.
6. **Modularity**: separate Runtime, Editor, and Test code with discrete `.asmdef` assemblies to eliminate circular dependencies and speed up domain reloads.

## 2. Architecture and Subsystems

- **Decoupled messaging**: prefer C# events or `ScriptableObject` event channels over tightly coupled global singletons; use allocation-free finite state machines for entity behavior.
- **Rendering & URP**: for Unity 6 URP custom passes, implement `ScriptableRendererFeature` + `RecordRenderGraph` (`RenderGraph`) rather than legacy `Execute` overrides; preserve SRP Batcher compatibility via `CBUFFER_START(UnityPerMaterial)`.
- **UI systems**: prefer UI Toolkit (UXML/USS) for editor tools and data-bound screens; for uGUI, split static vs dynamic `Canvas` hierarchies, disable `Raycast Target` on non-interactive graphics, and use TextMeshPro SDF atlases.
- **Physics**: use `Physics.*NonAlloc` / `Physics2D.*NonAlloc` with pre-allocated buffers, explicit `LayerMask` bitmasks, and `Rigidbody` interpolation rather than moving physics bodies via `Transform.position`.
- **Assets & Memory**: manage downloadable/large content via Addressables with explicit `Release`/`ReleaseInstance` lifecycle pairing; enforce Sprite Atlases and platform-appropriate texture/audio compression.
- **DOTS / ECS**: use `ISystem`, `IJobEntity`, `[BurstCompile]`, `NativeContainer`s, and `Unity.Mathematics` SIMD types for high-entity-count simulation hot paths.
