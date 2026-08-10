<template>

<div>

<nav class="navbar navbar-expand-lg bg-white border-bottom">

<div class="container">

<router-link
to="/trekker/dashboard"
class="navbar-brand fw-bold text-success"
>
TMA Trekker
</router-link>


<div>

<router-link
to="/trekker/dashboard"
class="btn btn-outline-success btn-sm"
>
Dashboard
</router-link>

</div>


</div>

</nav>



<div class="container py-5">


<div
v-if="loading"
class="alert alert-info"
>
Loading trek details...
</div>



<div
v-if="trek"
class="card shadow-sm"
>


<div class="card-body">


<h2>
{{trek.name}}
</h2>


<hr>


<p>
<b>Location:</b>
{{trek.location}}
</p>


<p>
<b>Difficulty:</b>
{{trek.difficulty}}
</p>


<p>
<b>Duration:</b>
{{trek.duration_days}} days
</p>


<p>
<b>Starting Date:</b>
{{trek.start_date}}
</p>


<p>
<b>Ending Date:</b>
{{trek.end_date}}
</p>


<p>
<b>Available Slots:</b>
{{trek.available_slots}}
</p>


<p>
<b>Description:</b>
{{trek.description}}
</p>



<button
class="btn btn-success"
@click="bookNow"
>
Book Now
</button>


</div>

</div>



</div>


</div>

</template>




<script>

import api from "../services/api";


export default{


data(){

return{

trek:null,
loading:false

}

},



created(){

this.loadTrek();

},



methods:{


async loadTrek(){


this.loading=true;


const id =
this.$route.params.id;



const response =
await api.get(`/trekker/treks/${id}`);



this.trek =
response.data.trek;



this.loading=false;


},



bookNow(){


this.$router.push({

path:"/trekker/booking-confirmation",

query:{
trek_id:this.trek.id
}

});


}


}


}


</script>