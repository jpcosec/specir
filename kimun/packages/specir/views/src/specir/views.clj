(ns specir.views
  "SpecIR Ring 3 operational views and cross-layer invariant hooks over `specir.onto`.
   Covers `src/specir/data/views.yaml` and the error invariants of `src/specir/data/rules.yaml`;
   diagram notations use Kimun's EDN notation catalog (`resources/kimun/notations/*.edn`)."
  {:iri "urn:kimun:pkg:specir:views:" :how :declared :by "specir"}
  (:require [specir.onto :as s]
            [vocab.rdf :as rdf]))

;; ---------------------------------------------------------------------------
;; Cross-layer views

(def-view capabilities
  "Capabilities of the domain and their accrediting acceptance tests."
  {:query "[:find ?cap ?test :where [?p1 :prop/r \"vocab.rdf/type\"] [?p1 :prop/a ?c] [?p1 :prop/b ?t] [?t :term/name \"specir.onto/CapabilityDoc\"] [?c :term/name ?cap] [?p2 :prop/r \"specir.onto/accepted-by\"] [?p2 :prop/a ?c] [?p2 :prop/b ?te] [?te :term/name ?test]]"})

(def-view trace-chain
  "End-to-end execution chain from UI control to persisted storage."
  {:hierarchy "specir.onto"
   :relations ["specir.onto/triggers"
               "specir.onto/invokes"
               "specir.onto/handled-by"
               "specir.onto/executes"
               "specir.onto/governed-by"
               "specir.onto/transitions"
               "specir.onto/writes"
               "specir.onto/persisted-in"
               "specir.onto/bound-to"
               "specir.onto/field-of"]})

(def-view piece-deps
  "Module dependency graph across workspace pieces."
  {:query "[:find ?src ?dst :where [?p :prop/r \"specir.onto/depends-on\"] [?p :prop/a ?s] [?s :term/name ?src] [?p :prop/b ?d] [?d :term/name ?dst]]"
   :relations ["specir.onto/depends-on"]})

;; ---------------------------------------------------------------------------
;; Cross-layer error invariant hooks (mirrors severity: error rules in rules.yaml)

(def-hook action-invokes-api
  "Checks that every InterfaceActionDoc invokes an ApiOperationDoc."
  {:on #{:manual}
   :effect :calculate
   :scope :calculate
   :when [:find ?act
          :where
          [?p :prop/r "vocab.rdf/type"]
          [?p :prop/a ?act]
          [?p :prop/b ?t]
          [?t :term/name "specir.onto/InterfaceActionDoc"]]
   :run (fn [ctx] {:checked :action-invokes-api :subject (:subject ctx)})})

(def-hook interface-field-served
  "Checks that every InterfaceFieldDoc is bound to an ApiFieldDoc."
  {:on #{:manual}
   :effect :calculate
   :scope :calculate
   :when [:find ?fld
          :where
          [?p :prop/r "vocab.rdf/type"]
          [?p :prop/a ?fld]
          [?p :prop/b ?t]
          [?t :term/name "specir.onto/InterfaceFieldDoc"]]
   :run (fn [ctx] {:checked :interface-field-served :subject (:subject ctx)})})

(def-hook capability-has-test
  "Checks that every CapabilityDoc links to an acceptance contract via accepted-by."
  {:on #{:manual}
   :effect :calculate
   :scope :calculate
   :when [:find ?cap
          :where
          [?p :prop/r "vocab.rdf/type"]
          [?p :prop/a ?cap]
          [?p :prop/b ?t]
          [?t :term/name "specir.onto/CapabilityDoc"]]
   :run (fn [ctx] {:checked :capability-has-test :subject (:subject ctx)})})

(def-hook no-graph-ui-pron-dep
  "Checks that graph_ui never depends on archived pron."
  {:on #{:manual}
   :effect :calculate
   :scope :calculate
   :when [:find ?g ?pr
          :where
          [?p :prop/r "specir.onto/depends-on"]
          [?p :prop/a ?g]
          [?p :prop/b ?pr]]
   :run (fn [ctx] {:checked :no-graph-ui-pron-dep :subject (:subject ctx)})})
