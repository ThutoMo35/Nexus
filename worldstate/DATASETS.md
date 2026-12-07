# Dataset acquisition plan and licence register

**Purpose:** obtain realistic reference data for simulation design, offline evaluation and original content production without contaminating commercial game assets or models with incompatible licence terms.

## Acquisition policy

1. Every source is recorded before download in `data/manifests/datasets.yml`.
2. Record provider, exact dataset/release, download date, checksum, source URL, licence URL/version, intended purpose, geographic coverage, personal-data assessment, redistribution limits and reviewer.
3. Separate **research-only** datasets from **commercial-production-approved** datasets at storage and pipeline level.
4. Never place raw datasets in Git. Use controlled object storage or local data volumes, checksums and access controls.
5. Do not infer commercial rights from a code repository's software licence; data and model weights may have separate terms.
6. Re-check upstream terms at every release. This register is a planning baseline, not legal advice.
7. Prefer synthetic scenarios and original recordings/created assets for production.

## Recommended sources

| Source | Useful content | Proposed use | Commercial status / action |
|---|---|---|---|
| CARLA 1.0 | controllable roads, vehicles, pedestrians, traffic lights, weather, sensors, scenarios | Primary traffic simulation lab; generate synthetic trajectories and test cases | CARLA code is MIT; CARLA assets are CC-BY according to its project licence. Track asset-level attribution and Unreal Engine terms separately. Review exact release dependencies. |
| OpenStreetMap | road graphs, street geometry, building footprints, points of interest | Prototype road-network topology and geographic reference | ODbL. Attribution and database share-alike obligations may apply. Consult legal review before bundling derived databases or tiles. |
| Poly Haven | HDRIs, textures, 3D models | Early environment art and lighting references | Assets are CC0 according to provider. Record asset URL and version anyway. |
| Waymo Open Dataset | vehicle/pedestrian/cyclist trajectories, perception and motion scenes | Research benchmarking and traffic-behaviour study only | Non-commercial licence. Dataset-derived models/derivatives are also restricted. Do not use for commercial production, commercial model training or deployed production systems without a separate written commercial licence. |
| Argoverse 2 | motion forecasting, maps, sensor data | Research-only prediction benchmarks and scenario analysis | CC BY-NC-SA 4.0 for dataset. Do not use in commercial production or commercial model training under the standard licence. |
| nuScenes | camera, lidar, radar, GPS/IMU and 3D annotations | Research-only multi-sensor and road-user taxonomy study | Standard dataset terms are non-commercial (CC BY-NC-SA 4.0 plus dataset terms). Obtain commercial permission before any commercial use. |
| Original NEXUS synthetic data | generated trajectories, events, citizen schedules and weather combinations | Primary commercial-safe simulation and QA corpus | NEXUS-owned if generated from original rules/assets and not derived from restricted source data; document generator version and provenance. |
| Commissioned / purchased assets | city props, vehicles, sounds, animations | Production content | Use only with written commercial game, modification, platform and distribution rights. Check model/texture/audio dependencies individually. |

## Official source links

- CARLA docs: https://carla-ue5.readthedocs.io/en/latest/
- CARLA repository and licence notes: https://github.com/carla-simulator/carla
- OpenStreetMap copyright and licence: https://www.openstreetmap.org/copyright
- Poly Haven asset licence: https://polyhaven.com/license
- Waymo Open Dataset terms: https://waymo.com/open/terms/
- Waymo Open Dataset overview: https://waymo.com/open/about/
- Argoverse 2 terms: https://www.argoverse.org/av2.html
- nuScenes: https://www.nuscenes.org/

## Acquisition phases

### Phase A — no-cost, low-risk foundation
- Build a source manifest schema and licence gate.
- Use original synthetic traffic/population scenarios generated from deterministic seeds.
- Use Poly Haven CC0 assets where asset provenance is recorded.
- Use OSM only after the team has implemented required attribution and ODbL review.
- Download CARLA only after pinning a compatible release, host OS, GPU and Unreal version; use it as an isolated simulator.

### Phase B — research sandbox
- Apply for Waymo, Argoverse 2 and nuScenes access only when a defined research experiment needs them.
- Keep each dataset in a separate non-commercial bucket/volume.
- Generate aggregate research findings; do not export restricted raw data, model weights or derived artefacts into production.
- Maintain a dataset-to-model lineage record. If a model touched a restricted dataset, mark the model restricted until reviewed.

### Phase C — commercial production
- Use CARLA-generated synthetic scenarios, original procedural maps and properly licensed commissioned data.
- Request explicit written commercial rights for any real-world dataset intended to affect production models or shipped content.
- Conduct privacy, geographic-data, database-rights and asset review before release.
- Sign off every production model against its full training-data lineage.

## Manifest example

```yaml
dataset_id: carla_1_0_sample
provider: CARLA
release: "1.0"
source_url: "https://carla-ue5.readthedocs.io/en/latest/"
license_url: "https://github.com/carla-simulator/carla"
license_class: "MIT-code-CC-BY-assets"
approved_uses:
  - "internal simulation"
  - "synthetic scenario generation"
commercial_use: "conditional_asset_level_review"
redistribution: "check_asset_level_terms"
raw_data_location: "external://nexus-datasets/carla/"
sha256_manifest: "required"
review_status: "pending"
reviewer: null
reviewed_at: null
```

## Data quality checks

- Schema and coordinate-system validation.
- Units, timestamps, frame rates and time-zone normalisation.
- Missing-value and duplicate detection.
- Geographic coverage and source bias assessment.
- Sensor calibration and coordinate-frame consistency where applicable.
- Trajectory continuity, impossible acceleration and teleport detection.
- Privacy screening and removal of identifying metadata.
- Train/validation/test split by scenario and geography to prevent leakage.
- Provenance check that rejects unregistered files and unknown model lineage.

## Production release gate

A dataset or model cannot enter a commercial build unless: licence class is compatible; required attribution is present; provenance and checksum are recorded; privacy review passes; model lineage is complete; redistribution rights are confirmed; and a named reviewer approves the manifest.
