package com.huanphan.ferderatedsystem;

import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.*;
import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class FinalRobustnessTests {
    final ObjectMapper json=new ObjectMapper();
    @Test void threePoliciesShareProductionEngineAndObservableState() throws Exception {
        var request=new ControlledAblationTests().request();var before=request.deepCopy();
        var controller=new FinalRobustnessController(json);var result=controller.replay(request);
        assertEquals(Set.of("A1","A3","A4"),json.convertValue(result,new com.fasterxml.jackson.core.type.TypeReference<Map<String,Object>>(){}).keySet());
        for(String policy:List.of("A1","A3","A4")) {
            assertEquals("FuzzyTopsisEngine",result.path(policy).path("engine").asText());
            assertEquals(result.path("A1").path("observations"),result.path(policy).path("observations"));
        }
        for(var row:result.path("A1").path("matrix").path("rows")) for(var cell:row) {
            assertEquals(cell.path("middle"),cell.path("lower"));assertEquals(cell.path("middle"),cell.path("upper"));
        }
        request.put("futureDropout",true);request.put("futureTrainingLoss",123);
        assertEquals(result.path("A4").path("ranking"),controller.replay(request).path("A4").path("ranking"));
        request.remove(List.of("futureDropout","futureTrainingLoss"));assertEquals(before,request);
    }
    @Test void pairedObservationProbesAndTrueTracesArePolicyIndependent() throws Exception {
        var request=new ControlledAblationTests().request();var config=(ObjectNode)request.path("config");
        var noise=((ObjectNode)config.path("fuzzySelection")).putObject("observationNoise");noise.put("scenario","U1");
        var controller=new FinalRobustnessController(json);var c1=json.treeToValue(config,ExperimentConfig.class);
        var u1=controller.observationTrace(c1);
        config.put("experimentId","different-policy-run");((ObjectNode)config.path("fuzzySelection")).put("uncertaintyMode","error_calibrated");
        var c2=json.treeToValue(config,ExperimentConfig.class);assertEquals(u1,controller.observationTrace(c2));
        noise.put("scenario","U2");var noisy=json.treeToValue(config,ExperimentConfig.class);var u2=controller.observationTrace(noisy);
        assertEquals(ScenarioTrace.generate(c1,json),ScenarioTrace.generate(noisy,json));
        for(int i=0;i<Math.min(100,u1.path("events").size());i++) for(String channel:List.of("timeRelativeDraw","reliabilityRelativeDraw"))
            assertEquals(3*u1.path("events").get(i).path(channel).asDouble(),u2.path("events").get(i).path(channel).asDouble(),1e-14);
        noise.put("scenario","U0");var u0=controller.observationTrace(json.treeToValue(config,ExperimentConfig.class));
        for(var event:u0.path("events")) {assertEquals(0,event.path("timeRelativeDraw").asDouble());assertEquals(0,event.path("reliabilityRelativeDraw").asDouble());}
    }
    @Test void channelReplayChangesOnlyIntendedObservationsAndNeverProfiles() throws Exception {
        var request=new ControlledAblationTests().request();var controller=new FinalRobustnessController(json);
        var noise=((ObjectNode)request.path("config").path("fuzzySelection")).putObject("observationNoise");noise.put("scenario","U0");
        var base=controller.replay(request);var profiles=request.path("selectorInput").deepCopy();
        noise.put("scenario","U2").put("timing",true).put("reliability",false);
        var time=controller.replay(request);
        for(String id:List.of("1","2","3")) {
            var a=base.path("A1").path("observations").path(id);var b=time.path("A1").path("observations").path(id);
            assertEquals(a.path("reliability"),b.path("reliability"));assertEquals(a.path("learningUtility"),b.path("learningUtility"));
            assertTrue(b.path("estimatedTime").asDouble()>=.7*a.path("estimatedTime").asDouble());
            assertTrue(b.path("estimatedTime").asDouble()<=1.3*a.path("estimatedTime").asDouble());
        }
        noise.put("timing",false).put("reliability",true);var reliability=controller.replay(request);
        for(String id:List.of("1","2","3"))assertEquals(base.path("A1").path("observations").path(id).path("estimatedTime"),reliability.path("A1").path("observations").path(id).path("estimatedTime"));
        assertEquals(profiles,request.path("selectorInput"));
    }
}
