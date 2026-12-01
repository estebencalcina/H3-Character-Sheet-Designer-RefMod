"""ReferenceV13 variant for text/RefMod without a source IMAGE."""
from .reference_v13_node import H3CharacterSheetDesignerReferenceV13, compile_reference13_state, runtime_max_resolution
from .off_compiler_13 import panel_instruction
from .state_13 import effective_views
from .reference_compiler import STYLE_PROMPTS

DEFAULT_DESCRIPTION = "Photorealistic adult character in a simple casual outfit, neutral studio lighting."

def compile_text_state(state_json, character_description=DEFAULT_DESCRIPTION, style='none', max_resolution=16384):
    result = compile_reference13_state(state_json, use_layout_image=False, style=style, max_resolution=max_resolution)
    state = result['state']
    views = effective_views(state)
    panels = result['semantic_layout']['panels']
    instructions = []
    for panel in panels:
        view = panel['id']
        instructions.append(f"{view}: region {panel['rect']}; " + panel_instruction(state, view, True))
    prompt = ('subject_definitions:\n<Subject 1> is one adult character defined by the text description and any loaded RefMod identity.\n'
              + character_description + '\n\nsummary:\nCreate one static reference image of <Subject 1>.\n\ndetailed_description:\n'
              + 'Plain white studio background. ' + STYLE_PROMPTS[style] + '\n'
              + '\n'.join(instructions) + '\n'
              + 'Keep the same identity in every selected view. Render exactly the selected views, with no extra panels or people. '
              + 'Use consistent body proportions and lighting. Keep the requested clothing and appearance. '
              + '\n[Shot 1] The finished image remains stationary throughout all five frames. No camera movement, transitions, or text.\n\noverall_soundscape:\nSilence.')
    result['prompt'] = prompt
    result['reference_plan'] = []
    return result

class H3CharacterSheetDesignerTextV13(H3CharacterSheetDesignerReferenceV13):
    DESCRIPTION = 'Original P-H3 ReferenceV13 designer adapted for text and RefMod without an input photograph. Same layout controls and output slots.'
    @classmethod
    def INPUT_TYPES(cls):
        spec = super().INPUT_TYPES()
        spec['required'].pop('character_image')
        spec['optional']['character_description'] = ('STRING', {'default': DEFAULT_DESCRIPTION, 'multiline': True, 'dynamicPrompts': False})
        return spec

    @classmethod
    def VALIDATE_INPUTS(cls, state_json, use_layout_image=False, style='none', character_description=DEFAULT_DESCRIPTION):
        if use_layout_image:
            return 'Text-only mode requires use_layout_image OFF.'
        return super().VALIDATE_INPUTS(state_json, False, style)

    def compile(self, state_json, reference_image_1=None, reference_image_2=None, use_layout_image=False, style='none', reference_image_3=None, character_description=DEFAULT_DESCRIPTION):
        if use_layout_image or any(x is not None for x in (reference_image_1, reference_image_2, reference_image_3)):
            raise ValueError('Text-only mode does not accept image references or a layout image.')
        result = compile_text_state(state_json, character_description, style, runtime_max_resolution())
        return (result['prompt'], result['width'], result['height'], None, None, None, None, None)
