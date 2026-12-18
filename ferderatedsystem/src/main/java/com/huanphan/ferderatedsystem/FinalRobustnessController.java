package com.huanphan.ferderatedsystem;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import com.huanphan.ferderatedsystem.selection.fuzzy.*;
import org.springframework.web.bind.annotation.*;
import java.util.*;

/** Analysis-only endpoints. Neither future outcomes nor trace probes enter selectors. */
@RestController
public class FinalRobustnessController {
    private final ObjectMapper json;
    public FinalRobustnessController(ObjectMapper json) {this.json=json;}
    @PostMapping("/research/final-robustness/replay")
    public ObjectNode replay(@RequestBody JsonNode request) throws Exception {
        int round=request.path("round").asInt();
        if(round<1) throw new IllegalArgumentException("Pre-decision round required");
        var input=request.path("selectorInput");
        var clients=Arrays.asList(json.treeToValue(input.path("eligibleClients"),ClientProfile[].class));
        var history=json.treeToValue(input.path("history"),SelectionHistory.class);
        if(history==null) throw new IllegalArgumentException("Immutable pre-decision history required");
        var output=json.createObjectNode();
        for(String policy:List.of("A1","A3","A4")) {
            var template=(ObjectNode)request.path("config").deepCopy();template.put("selection","fuzzy_topsis");
            ((ObjectNode)template.path("fuzzySelection")).put("uncertaintyMode",switch(policy) {
                case "A1" -> "crisp";case "A3" -> "history_based";default -> "error_calibrated";
            });
            var c=json.treeToValue(template,ExperimentConfig.class);c.check();
            long start=System.nanoTime();
            var feasible=Policies.feasibleClients(clients,c,round);
            var extracted=new ClientCriteriaExtractor().extract(feasible,c,round,history,null);
            var ranked=new FuzzyTopsisEngine().rank(extracted.matrix(),c.fuzzySelection().epsilon);
            var result=output.putObject(policy);
            result.set("scores",json.valueToTree(ranked.scores()));
            result.set("ranking",json.valueToTree(CrispTopsisEngine.order(ranked.scores())));
            result.set("widths",json.valueToTree(extracted.widths()));
            result.set("observations",json.valueToTree(extracted.observations()));
            result.set("matrix",json.valueToTree(extracted.matrix()));
            result.put("engine","FuzzyTopsisEngine");result.put("selectorMs",(System.nanoTime()-start)/1e6);
        }
        return output;
    }
    @PostMapping("/research/final-robustness/observation-trace")
    public ObjectNode observationTrace(@RequestBody ExperimentConfig c) {
        c.check();var noise=c.fuzzySelection().observationNoise;
        if(noise==null) throw new IllegalArgumentException("Explicit observation noise required");
        var out=json.createObjectNode();out.put("definition","observation-v1-reference-probes");
        out.put("scenario",noise.scenario);out.put("seed",c.seed());out.put("rounds",c.rounds());out.put("clients",c.totalClients());
        out.put("timing",noise.timing);out.put("reliability",noise.reliability);
        out.put("scope","Diagnostic factors only; probability clipping on actual bases is logged separately. Common draws also span partitions.");
        var rows=out.putArray("events");
        for(int round=1;round<=c.rounds();round++) for(int id=0;id<c.totalClients();id++) {
            // p=.5 cannot clip under +/-30%; avoids changing the existing noise implementation.
            rows.addObject().put("round",round).put("client",id)
                .put("timeRelativeDraw",noise.observe(1,c.seed(),round,id,"time")-1)
                .put("reliabilityRelativeDraw",noise.observe(.5,c.seed(),round,id,"reliability")/.5-1);
        }
        return out;
    }
}
