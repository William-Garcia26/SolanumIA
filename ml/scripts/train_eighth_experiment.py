"""Eighth local academic MobileNetV2 fine-tuning run, resumable by epoch."""
from __future__ import annotations
import argparse, csv, hashlib, json, os, sys, time
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path
import numpy as np
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1"); os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1"); os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
import tensorflow as tf
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "ml/src"), str(ROOT / "ml/scripts")]
from evaluate_academic_experiment import calculate_metrics
from train_fourth_experiment import EpochCheckpoints, _canonical_hash, _restore_callback_state, evaluate
from train_sixth_experiment import configure_trainability, load_verified_final_checkpoint
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import CandidateImage, CandidateManifest, inspect_candidate_batches
from solanumia_ml.preparation import _verified_inventory
from solanumia_ml.training_observer import HttpTrainingObserver, NullTrainingObserver

MANIFEST = ROOT / "reports/generated/manifiesto-octavo-10757-autorizacion-verbal.csv"
SEVENTH = ROOT / "model_artifacts/academico_septimo_20261027T074642577284Z"
SAFE = ROOT / "reports/candidatos-ampliacion-quinto-no-autorizados.csv"
PROTECTED = ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv"
INSPECTIONS = (ROOT / "data/manifests/plantvillage_tomato_inspection.json", ROOT / "data/manifests/tomato_village_inspection.json")
ROOTS = {"plantvillage-emmarex-plantdisease": ROOT / "data/raw/plantvillage/PlantVillage", "tomato-village-mamta-joshi-gehlot-github": ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"}
EPOCHS, BATCH_SIZE, LEARNING_RATE, SEED = 8, 16, 2e-6, 20261028
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def rows(p):
    with Path(p).open(encoding="utf-8", newline="") as f: return list(csv.DictReader(f))
def callbacks(): return [tf.keras.callbacks.EarlyStopping(monitor="val_loss", min_delta=.001, patience=3), tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=.5, patience=2, min_delta=.001, min_lr=1e-7)]
def restore_checkpoint(store, checkpoint):
    """Restore a validated Keras archive without comparing unstable config JSON.

    Keras 3 may normalize nested ``trainable`` flags while deserializing a
    model.  The immutable archive digest and complete experiment identity are
    authoritative; comparing ``model.to_json()`` before and after the
    round-trip is not.  The archive includes the compiled optimizer state.
    """
    state = store._validate(checkpoint)
    model = tf.keras.models.load_model(checkpoint / "model.keras")
    if model.output_shape[-1] != 18 or model.optimizer is None:
        raise ValueError("Checkpoint model is not a compiled 18-class model")
    return model, state
def build():
    cfg = first_experiment_config(); by_class = {(c.source_id,c.original_label):c.index for c in cfg.classes}
    selected = rows(MANIFEST); seventh = json.loads((SEVENTH/"metadata.json").read_text(encoding="utf-8"))
    protected = {r["image_id"]:r for r in rows(PROTECTED)}; components = {r["image_id"]:r["component_id"] for r in rows(SAFE)}; components.update({i:r["component_id"] for i,r in protected.items()})
    valid_ids = seventh["split"]["validation"]
    if len(selected)!=10757 or len({r['image_id'] for r in selected})!=10757 or set(valid_ids)&{r['image_id'] for r in selected}: raise ValueError("Selection/validation identity contamination")
    def item(r, component=None):
        source, relative = r["source_id"], r["relative_path"]
        return CandidateImage(r["image_id"],source,r["original_label"],relative,component or r["component_id"],"desarrollo",r.get("authorization_status","AUTORIZACION_VERBAL_DECLARADA_USO_ACADEMICO_LOCAL"),"octavo-10757-conservador-v1",by_class[(source,r["original_label"])],ROOTS[source]/relative)
    train = tuple(item(r) for r in selected)
    inventory_dict = {}
    for p in INSPECTIONS:
        for r in json.loads(p.read_text(encoding="utf-8"))["records"]: inventory_dict[(r["source_id"],r["image_path"])] = r
    valid=[]
    for image_id in valid_ids:
        source, relative = image_id.split(":",1); inv=inventory_dict[(source,relative)]
        valid.append(CandidateImage(image_id,source,inv["original_label"],relative,components[image_id],"desarrollo","PROTEGIDO_VALIDACION_INTERNA","septimo-protegido",by_class[(source,inv["original_label"])],ROOTS[source]/relative))
    if {r.component_id for r in train}&{r.component_id for r in valid}: raise ValueError("Component contamination")
    manifests={};
    for p in INSPECTIONS:
        payload=p.read_bytes(); manifests[json.loads(payload)["source"]["source_id"]]=payload
    inventory=_verified_inventory(manifests,dict(cfg.manifest_sha256),cfg)
    return cfg, CandidateManifest(sha(MANIFEST),"octavo-10757-conservador-v1",train),train,tuple(valid),inventory,seventh
def main():
    parser=argparse.ArgumentParser(); parser.add_argument("--resume",type=Path); parser.add_argument("--live",action="store_true"); args=parser.parse_args()
    cfg, manifest, train, valid, inventory, seventh=build(); counts=np.bincount([r.class_index for r in train],minlength=18); weights=np.minimum(np.sqrt(len(train)/(18*counts)),4).astype("float32")
    output=args.resume or ROOT/"model_artifacts"/("academico_octavo_"+datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"));
    if args.resume:
        if not output.is_dir() or (output/"model.keras").exists(): raise ValueError("Resume requires unfinished eighth directory")
    else: output.mkdir(exist_ok=False)
    def batches(records): return inspect_candidate_batches(replace(manifest,records=tuple(records)),"desarrollo",batch_size=BATCH_SIZE,inventory=inventory)
    tf.keras.utils.set_random_seed(SEED); rng=np.random.default_rng(SEED); started=time.monotonic()
    with tf.device("/CPU:0"):
        model=tf.keras.models.load_model(SEVENTH/"model.keras"); _, layers=configure_trainability(model); model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE))
        identity={"experiment":"octavo-ajuste-fino-10757-conservador","source_model_sha256":sha(SEVENTH/"model.keras"),"manifest_sha256":sha(MANIFEST),"seed":SEED,"epochs":EPOCHS,"batch_size":BATCH_SIZE,"learning_rate":LEARNING_RATE,"classes":[asdict(c) for c in cfg.classes],"split_sha256":_canonical_hash({"train":[r.image_id for r in train],"validation":[r.image_id for r in valid]}),"class_weights":weights.tolist(),"architecture_sha256":_canonical_hash(json.loads(model.to_json()))}
        store=EpochCheckpoints(output,identity); cbs=callbacks()
        for cb in cbs: cb.set_model(model); cb.set_params({"epochs":EPOCHS,"steps":(len(train)+BATCH_SIZE-1)//BATCH_SIZE,"verbose":0}); cb.on_train_begin()
        history=[]; best_loss=float("inf"); best_epoch=start_epoch=0; last=store.directory/"preflight"
        if args.resume:
            completed=sorted(p for p in store.directory.glob("epoch_*") if p.is_dir())
            # A run can be interrupted after its preservation preflight and
            # before epoch 1.  That checkpoint is intentionally named
            # ``preflight`` and must be a valid resume point.
            last=completed[-1] if completed else store.directory/"preflight"
            if not last.is_dir(): raise ValueError("Resume requires a valid preflight or epoch checkpoint")
            model,state=restore_checkpoint(store,last); [cb.set_model(model) for cb in cbs]; _restore_callback_state(cbs,state["callbacks"]); rng.bit_generator.state=state["rng_state"]; history,best_loss,best_epoch,start_epoch=state["history"],state["best_validation_loss"],state["best_epoch"],state["completed_epoch"]
        else: store.save(model,0,[],float("inf"),0,cbs,rng.bit_generator.state); (store.directory/"epoch_0000").rename(store.directory/"preflight")
        observer = (HttpTrainingObserver(EPOCHS, (len(train)+BATCH_SIZE-1)//BATCH_SIZE,
                    history=history, resumed_from_epoch=start_epoch,
                    checkpoint={"name": last.name, "completed_epoch": start_epoch, "validated": True})
                    if args.live else NullTrainingObserver(EPOCHS, (len(train)+BATCH_SIZE-1)//BATCH_SIZE))
        with observer as live:
          for epoch in range(start_epoch,EPOCHS):
            total=correct=n=0
            for number, (pixels, labels, _) in enumerate(batches([train[i] for i in rng.permutation(len(train))]), 1):
                with tf.GradientTape() as tape: pred=model(pixels,training=True); losses=tf.keras.losses.sparse_categorical_crossentropy(labels,pred); loss=tf.reduce_mean(losses*tf.gather(weights,labels))
                grads=tape.gradient(loss,model.trainable_weights)
                if not bool(tf.math.is_finite(loss)) or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g))) for g in grads): raise RuntimeError("Invalid loss/gradient")
                model.optimizer.apply_gradients(zip(grads,model.trainable_weights)); total+=float(tf.reduce_sum(losses)); correct+=int(np.sum(np.argmax(pred.numpy(),axis=1)==labels)); n+=len(labels)
                live.batch(epoch+1,number,total/n,correct/n)
            vl, metrics, _=evaluate(model,batches,valid,cfg.classes); entry={"epoch":epoch+1,"training_loss":total/n,"training_accuracy":correct/n,"validation_loss":vl,"validation_accuracy":metrics["accuracy"],"validation_macro_f1":metrics["macro_f1"],"learning_rate":float(model.optimizer.learning_rate.numpy())}; history.append(entry)
            if vl<best_loss: best_loss,best_epoch=vl,epoch+1
            [cb.on_epoch_end(epoch,{"val_loss":vl}) for cb in cbs]; checkpoint=store.save(model,epoch+1,history,best_loss,best_epoch,cbs,rng.bit_generator.state)
            live.epoch({"epoch":epoch+1,"loss":entry["training_loss"],"training_accuracy":entry["training_accuracy"],"validation_loss":vl,"validation_accuracy":metrics["accuracy"],"validation_macro_f1":metrics["macro_f1"],"validation_balanced_accuracy":metrics["balanced_accuracy"],"learning_rate":entry["learning_rate"]})
            live.checkpoint(checkpoint.name,epoch+1); print(json.dumps(entry),flush=True)
            if model.stop_training: break
        [cb.on_train_end() for cb in cbs]; model=load_verified_final_checkpoint(store,store.directory/f"epoch_{best_epoch:04d}"); vl,metrics,details=evaluate(model,batches,valid,cfg.classes); model.save(output/"model.keras")
    evaluation={**metrics,"validation_loss":vl,"samples":len(valid),"predictions":details,"model_sha256":sha(output/"model.keras")}; (output/"evaluation.json").write_text(json.dumps(evaluation,indent=2),encoding="utf-8")
    compare={k:metrics[k]-seventh["validation"][k] for k in ("accuracy","macro_f1","balanced_accuracy")}; compare["validation_loss"]=vl-seventh["best_validation_loss"]
    meta={"classification":"EXPERIMENTAL_ACADEMICO_LOCAL","authorization":"AUTORIZACION VERBAL DECLARADA — USO ACADEMICO LOCAL","experiment":"octavo-ajuste-fino-10757-conservador","images":{"train":len(train),"validation_protected":len(valid)},"epochs":len(history),"max_epochs":EPOCHS,"best_epoch":best_epoch,"best_validation_loss":best_loss,"batch_size":BATCH_SIZE,"learning_rate":LEARNING_RATE,"class_weights":weights.tolist(),"fine_tune_layers":layers,"batch_normalization":"all frozen; inherited base invoked with training=False","augmentation":"inherited seventh model; train only: flip, rotation +/-10°, zoom 0.9–1.1","manifest":str(MANIFEST),"manifest_sha256":sha(MANIFEST),"split":{"train":[r.image_id for r in train],"validation":[r.image_id for r in valid]},"history":history,"validation":metrics,"predictions":details,"comparison_with_seventh":compare,"checkpoints":"checkpoints/epoch_#### full model, optimizer, callbacks and RNG state","seconds":time.monotonic()-started}; (output/"metadata.json").write_text(json.dumps(meta,indent=2,ensure_ascii=False),encoding="utf-8"); print(f"Results: {output}")
if __name__ == "__main__": main()
